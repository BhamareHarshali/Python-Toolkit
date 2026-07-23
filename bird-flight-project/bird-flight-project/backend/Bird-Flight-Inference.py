"""
Bird flight control in a forest using MediaPipe Hands and OpenCV.
Supports screen wrapping — if the bird exits any side, it reappears
from the opposite direction.

HOW IT WORKS:
- Opens your webcam and detects your hand using MediaPipe
- Pinch (thumb + index finger) = bird flaps UP
- Move index finger left/right = bird moves horizontally
- Gravity pulls the bird down constantly (like real flight physics)
- The bird wraps around the screen edges (goes off left → appears on right)
"""

import cv2
import mediapipe as mp
import numpy as np
import math
import os

# ─────────────────────────────────────────────
#  SETTINGS — change these to customize the game
# ─────────────────────────────────────────────
VIDEO_SOURCE       = 0             # 0 = default webcam
BIRD_IMAGE_PATH    = "../frontend/bird-image.png"
FOREST_IMAGE_PATH  = "../frontend/forest-image.png"
WINDOW_SCENE       = "Bird Flight - Forest Controlled"
WINDOW_HAND        = "Hand Tracking View"

# Physics parameters
GRAVITY             = 0.7          # How fast the bird falls each frame
FLAP_IMPULSE        = -10.5        # Upward speed boost when pinch is detected
HORIZONTAL_LERP     = 0.18         # How smoothly the bird follows your finger (0=no movement, 1=instant)
MAX_FALL_SPEED      = 20.0         # Maximum downward speed
MAX_UP_SPEED        = -18.0        # Maximum upward speed
PINCH_THRESHOLD_NORM = 0.06        # How close thumb+index must be to count as a pinch (smaller = tighter)
BIRD_SCALE          = 0.22         # Bird size relative to window width

# MediaPipe setup — initializes the hand detection module
mp_hands   = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


def overlay_png_alpha(bg, fg, x, y, scale=1.0):
    """
    Draws a transparent PNG (fg) on top of a background image (bg).
    x, y = center position of the bird on screen.
    scale = how big to draw the bird.
    """
    fh, fw = fg.shape[:2]
    if scale != 1.0:
        fw_new = max(1, int(fw * scale))
        fh_new = max(1, int(fh * scale))
        fg = cv2.resize(fg, (fw_new, fh_new), interpolation=cv2.INTER_AREA)
        fh, fw = fg.shape[:2]

    # Calculate top-left corner from center position
    x0, y0 = int(x - fw // 2), int(y - fh // 2)
    x1, y1 = x0 + fw, y0 + fh
    h, w   = bg.shape[:2]

    # Skip if completely off-screen
    if x1 < 0 or y1 < 0 or x0 >= w or y0 >= h:
        return bg

    # Clip to screen bounds
    xa0, ya0 = max(0, x0), max(0, y0)
    xa1, ya1 = min(w, x1), min(h, y1)
    fg_x0, fg_y0 = xa0 - x0, ya0 - y0
    fg_x1, fg_y1 = fg_x0 + (xa1 - xa0), fg_y0 + (ya1 - ya0)

    # Alpha blending: mix bird pixels with background using the alpha channel
    alpha     = fg[fg_y0:fg_y1, fg_x0:fg_x1, 3:4] / 255.0
    fg_rgb    = fg[fg_y0:fg_y1, fg_x0:fg_x1, :3]
    bg_region = bg[ya0:ya1, xa0:xa1]
    comp      = (alpha * fg_rgb + (1 - alpha) * bg_region).astype(np.uint8)
    bg[ya0:ya1, xa0:xa1] = comp
    return bg


def main():
    # ── Open webcam ──
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    if not cap.isOpened():
        print("Cannot open webcam. Check VIDEO_SOURCE setting.")
        return

    # ── Load images ──
    forest_img = None
    if os.path.exists(FOREST_IMAGE_PATH):
        forest_img = cv2.imread(FOREST_IMAGE_PATH)
    else:
        print("Warning: Forest image not found at", FOREST_IMAGE_PATH)

    bird_img = None
    if os.path.exists(BIRD_IMAGE_PATH):
        bird_img = cv2.imread(BIRD_IMAGE_PATH, cv2.IMREAD_UNCHANGED)  # UNCHANGED keeps alpha channel
        if bird_img is None or bird_img.shape[2] != 4:
            print("Warning: Bird image must be a PNG with transparency (RGBA).")
            bird_img = None
    else:
        print("Warning: Bird image not found at", BIRD_IMAGE_PATH)

    # Read one frame just to know screen dimensions
    ret, frame = cap.read()
    if not ret:
        print("Could not read from webcam.")
        return
    fh, fw = frame.shape[:2]

    if forest_img is not None:
        forest_img = cv2.resize(forest_img, (fw, fh))

    # ── Bird starting state ──
    bird_x = fw // 2        # horizontal position (starts in center)
    bird_y = fh // 3        # vertical position (starts in upper third)
    bird_vy = 0.0           # vertical velocity (positive = falling down)
    bird_size_px = int(fw * BIRD_SCALE)

    # ── MediaPipe hand detector ──
    hands = mp_hands.Hands(
        static_image_mode=False,      # False = video stream mode (faster)
        max_num_hands=1,              # Only track 1 hand
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )

    smooth_target_x = bird_x
    frame_idx       = 0
    last_pinch_frame = -999
    pinch_cooldown  = 6   # minimum frames between flaps (prevents double-flap)

    cv2.namedWindow(WINDOW_SCENE, cv2.WINDOW_NORMAL)
    cv2.namedWindow(WINDOW_HAND,  cv2.WINDOW_NORMAL)

    print("Game started! Pinch to flap | Move index finger to steer | Q=Quit | R=Reset")

    # ── Main game loop ──
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Flip horizontally so it acts like a mirror (more natural control)
        frame    = cv2.flip(frame, 1)
        rgb      = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res      = hands.process(rgb)        # Run hand detection
        h, w     = frame.shape[:2]
        frame_idx += 1

        current_target_x = bird_x
        pinch_detected   = False
        pinch_strength   = 0.0

        # ── Process hand landmarks if a hand is found ──
        if res.multi_hand_landmarks:
            lm      = res.multi_hand_landmarks[0].landmark
            # landmark[4] = thumb tip, landmark[8] = index finger tip
            thumb   = np.array([lm[4].x, lm[4].y])
            index   = np.array([lm[8].x, lm[8].y])
            thumb_p = np.array([int(thumb[0] * w), int(thumb[1] * h)])
            index_p = np.array([int(index[0] * w), int(index[1] * h)])

            # Pinch = distance between thumb tip and index tip (normalized to screen diagonal)
            pinch_dist  = np.linalg.norm(thumb_p - index_p)
            diag        = math.hypot(w, h)
            pinch_norm  = pinch_dist / (diag + 1e-6)

            if pinch_norm < PINCH_THRESHOLD_NORM:
                pinch_detected = True
                pinch_strength = 1.0 - pinch_norm / PINCH_THRESHOLD_NORM

            # Bird follows index finger's horizontal position
            current_target_x = int(index[0] * w)

            # Draw hand skeleton on the Hand Tracking window
            mp_drawing.draw_landmarks(frame, res.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS)
            cv2.circle(frame, tuple(index_p), 6, (0, 255, 0), -1)    # green = index
            cv2.circle(frame, tuple(thumb_p), 6, (0, 180, 255), -1)  # orange = thumb
            cv2.line(frame, tuple(thumb_p), tuple(index_p), (255, 255, 255), 2)

        # ── Smooth horizontal movement (lerp = linear interpolation) ──
        smooth_target_x = int(smooth_target_x * (1 - HORIZONTAL_LERP) + current_target_x * HORIZONTAL_LERP)
        bird_x = smooth_target_x

        # ── Apply flap physics ──
        if pinch_detected and (frame_idx - last_pinch_frame) > pinch_cooldown:
            bird_vy += FLAP_IMPULSE * (0.7 + 0.3 * pinch_strength)  # stronger pinch = bigger flap
            last_pinch_frame = frame_idx

        # ── Apply gravity every frame ──
        bird_vy += GRAVITY
        bird_vy  = float(np.clip(bird_vy, MAX_UP_SPEED, MAX_FALL_SPEED))
        bird_y  += bird_vy

        # ── Screen wrapping: exit one side → reappear on opposite side ──
        half = bird_size_px // 2
        if bird_x < -half:           bird_x = w + half
        elif bird_x > w + half:      bird_x = -half
        if bird_y < -half:           bird_y = h + half
        elif bird_y > h + half:      bird_y = -half

        # ── Render the forest scene ──
        if forest_img is not None:
            frame_scene = forest_img.copy()
        else:
            frame_scene = np.full_like(frame, (34, 139, 34))  # green fallback

        if bird_img is not None:
            scale       = bird_size_px / bird_img.shape[1]
            frame_scene = overlay_png_alpha(frame_scene, bird_img, int(bird_x), int(bird_y), scale)
        else:
            cv2.circle(frame_scene, (int(bird_x), int(bird_y)), 20, (0, 255, 255), -1)  # yellow dot fallback

        # ── HUD (heads-up display) ──
        cv2.putText(frame_scene, "Pinch=Flap | Move Index=Horizontal | Q=Quit | R=Reset",
                    (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        cv2.putText(frame_scene, f"vy={bird_vy:.1f}", (10, h - 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 0), 1)

        # ── Show windows ──
        cv2.imshow(WINDOW_SCENE, frame_scene)
        cv2.imshow(WINDOW_HAND, frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            bird_x, bird_y, bird_vy = fw // 2, fh // 3, 0.0  # reset to start

    # ── Cleanup ──
    cap.release()
    cv2.destroyAllWindows()
    hands.close()


if __name__ == "__main__":
    main()
