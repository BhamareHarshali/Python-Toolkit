# ============================================================
#   FILE: gesture_engine.py
#   ROLE: BACKEND — Hand detection, gesture recognition,
#                   brightness control.
#
#   Responsibilities:
#     - Initialize and run Google MediaPipe Hands model
#     - Extract 21 hand landmark pixel positions each frame
#     - Detect PINCH gesture (landmark 4 + 8 distance)
#     - Count extended fingers (0–5) for brightness
#     - Apply smoothing across last 5 frames
#     - Manage 0.8s cooldown timers
#     - Set real screen brightness via sbc library
#     - Return a clean result dictionary to main.py
#
#   This file has ZERO knowledge of:
#     - Tkinter / any UI framework
#     - Game rules (board, players, winning)
# ============================================================

import cv2
import mediapipe as mp
import numpy as np
import math
import time
from collections import Counter

try:
    import screen_brightness_control as sbc
    BRIGHTNESS_SUPPORTED = True
except ImportError:
    BRIGHTNESS_SUPPORTED = False


class GestureEngine:
    """
    AI eyes of the project — processes webcam frames and returns
    gesture data as a structured dictionary.

    Integration contract with main.py
    ----------------------------------
    result = engine.process_frame(frame)

    result keys:
        hand_found    bool    True if a hand was detected
        gesture       str     'pinch' | 'fist' | 'palm' | 'fingers_N' | 'none'
        finger_row    int     grid row index (-1 if off grid)
        finger_col    int     grid col index (-1 if off grid)
        avg_dist      float   smoothed thumb–index distance in pixels
        brightness    int     current brightness level 0–100
        gesture_text  str     human-readable label for UI display
        pinch_ready   bool    True if cooldown has passed for a new pinch
    """

    def __init__(self, cell_size: int = 200):
        self.cell_size = cell_size

        # MediaPipe Hands model
        self.mp_hands = mp.solutions.hands
        self.hands    = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.75,
            min_tracking_confidence=0.75
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Pinch smoothing — rolling buffer of last 5 distances
        self.dist_buffer     = []
        self.last_pinch_time = 0
        self.pinch_delay     = 0.8   # seconds

        # Brightness smoothing — rolling buffer of last 5 finger counts
        self.brightness      = 50
        self.gesture_history = []
        self.last_bri_time   = 0
        self.bri_delay       = 0.8   # seconds

    # ──────────────────────────────────────────────────────
    #   PUBLIC API
    # ──────────────────────────────────────────────────────

    def process_frame(self, frame) -> dict:
        """
        Process a single BGR webcam frame.
        Modifies frame in-place (draws hand skeleton + dots).
        Returns a result dictionary (see class docstring).
        """
        rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        # Default output — no hand present
        output = {
            'hand_found'  : False,
            'gesture'     : 'none',
            'finger_row'  : -1,
            'finger_col'  : -1,
            'avg_dist'    : 999,
            'brightness'  : self.brightness,
            'gesture_text': 'No hand detected',
            'pinch_ready' : False,
        }

        if not results.multi_hand_landmarks:
            return output

        # ── Extract landmarks ──────────────────────────────
        handLms = results.multi_hand_landmarks[0]
        h, w, _ = frame.shape
        lmList  = [(int(lm.x * w), int(lm.y * h)) for lm in handLms.landmark]

        index_tip = lmList[8]   # Index fingertip
        thumb_tip = lmList[4]   # Thumb tip

        # ── Draw skeleton overlay on frame ────────────────
        self.mp_draw.draw_landmarks(frame, handLms, self.mp_hands.HAND_CONNECTIONS)
        cv2.circle(frame, index_tip, 10, (0, 255, 255), -1)   # cyan
        cv2.circle(frame, thumb_tip, 10, (255, 128, 0),  -1)   # orange
        cv2.line(frame, index_tip, thumb_tip, (200, 200, 255), 2)

        # ── Determine grid cell ───────────────────────────
        row = index_tip[1] // self.cell_size
        col = index_tip[0] // self.cell_size

        # ── Pinch distance (Euclidean / Pythagorean) ──────
        dist = math.hypot(index_tip[0] - thumb_tip[0],
                          index_tip[1] - thumb_tip[1])
        self.dist_buffer.append(dist)
        if len(self.dist_buffer) > 5:
            self.dist_buffer.pop(0)
        avg_dist = float(np.mean(self.dist_buffer))

        now = time.time()

        # ── Gesture decision ──────────────────────────────
        if avg_dist < 35:
            gesture      = 'pinch'
            gesture_text = 'PINCH — Placing mark!'

        else:
            # Not a pinch → count fingers for brightness
            count = self._count_fingers(handLms)
            self.gesture_history.append(count)
            if len(self.gesture_history) > 5:
                self.gesture_history.pop(0)
            smooth = Counter(self.gesture_history).most_common(1)[0][0]

            if smooth == 0:
                gesture      = 'fist'
                gesture_text = 'FIST — Brightness DOWN'
                if now - self.last_bri_time > self.bri_delay:
                    self._apply_brightness(-5)
                    self.last_bri_time = now

            elif smooth == 5:
                gesture      = 'palm'
                gesture_text = 'OPEN PALM — Brightness UP'
                if now - self.last_bri_time > self.bri_delay:
                    self._apply_brightness(+5)
                    self.last_bri_time = now

            else:
                gesture      = f'fingers_{smooth}'
                gesture_text = f'{smooth} finger(s)'

        output.update({
            'hand_found'  : True,
            'gesture'     : gesture,
            'finger_row'  : row,
            'finger_col'  : col,
            'avg_dist'    : avg_dist,
            'brightness'  : self.brightness,
            'gesture_text': gesture_text,
            'pinch_ready' : (now - self.last_pinch_time > self.pinch_delay),
        })
        return output

    def confirm_pinch(self) -> None:
        """
        Call after a pinch successfully places a mark.
        Resets pinch cooldown timer.
        """
        self.last_pinch_time = time.time()

    def release(self) -> None:
        """Release MediaPipe resources on app exit."""
        self.hands.close()

    # ──────────────────────────────────────────────────────
    #   PRIVATE HELPERS
    # ──────────────────────────────────────────────────────

    def _count_fingers(self, hand_landmarks) -> int:
        """
        Count how many fingers are fully extended (0–5).

        Thumb  : compared on X axis (opens sideways)
        Others : compared on Y axis (tip above PIP joint = up)
        """
        fingers   = []
        landmarks = hand_landmarks.landmark

        # Thumb
        t_tip = landmarks[self.mp_hands.HandLandmark.THUMB_TIP]
        t_ip  = landmarks[self.mp_hands.HandLandmark.THUMB_IP]
        fingers.append(1 if t_tip.x < t_ip.x else 0)

        # Index, Middle, Ring, Pinky
        tips = [self.mp_hands.HandLandmark.INDEX_FINGER_TIP,
                self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
                self.mp_hands.HandLandmark.RING_FINGER_TIP,
                self.mp_hands.HandLandmark.PINKY_TIP]
        pips = [self.mp_hands.HandLandmark.INDEX_FINGER_PIP,
                self.mp_hands.HandLandmark.MIDDLE_FINGER_PIP,
                self.mp_hands.HandLandmark.RING_FINGER_PIP,
                self.mp_hands.HandLandmark.PINKY_PIP]

        for tip, pip in zip(tips, pips):
            fingers.append(1 if landmarks[tip].y < landmarks[pip].y else 0)

        return sum(fingers)

    def _apply_brightness(self, delta: int) -> None:
        """
        Adjust brightness by delta and apply to real screen.
        Clamps result to [0, 100].
        """
        self.brightness = max(0, min(100, self.brightness + delta))
        if BRIGHTNESS_SUPPORTED:
            try:
                sbc.set_brightness(self.brightness)
            except Exception:
                pass  # gracefully skip if monitor doesn't support it
