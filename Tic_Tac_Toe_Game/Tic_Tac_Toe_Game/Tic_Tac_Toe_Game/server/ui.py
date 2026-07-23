# ============================================================
#   FILE: ui.py
#   ROLE: FRONTEND — Tkinter desktop window.
#
#   Responsibilities:
#     - Build and manage all Tkinter widgets
#     - Display the live webcam video feed
#     - Show game status, brightness level, and gesture name
#     - Receive button-click callbacks from main.py
#     - Expose public update methods for main.py to call
#
#   This file has ZERO knowledge of:
#     - Game rules (board state, winners, turns)
#     - MediaPipe, OpenCV, or hand gestures
#     - Webcam or brightness logic
#
#   Callback pattern
#   ----------------
#   AppUI receives four functions at construction time
#   (on_start, on_stop, on_reset, on_quit).
#   It never knows what they do — it simply calls them
#   when the matching button is clicked.
# ============================================================

import tkinter as tk
from tkinter import Label, Button, Frame
from PIL import Image, ImageTk


class AppUI:
    """
    Pure Tkinter frontend — the visual face of the application.

    Public update methods (called by AppController in main.py):
        show_frame(img_rgb)          – render a new webcam frame
        set_status(text, color)      – update game-status label
        set_brightness(value)        – update brightness % label
        set_gesture(text, color)     – update gesture-name label
    """

    def __init__(self, root, on_start, on_stop, on_reset, on_quit):
        """
        Parameters
        ----------
        root     : tk.Tk   – the Tkinter root window
        on_start : callable – invoked when Start button clicked
        on_stop  : callable – invoked when Stop  button clicked
        on_reset : callable – invoked when Restart button clicked
        on_quit  : callable – invoked when Quit  button clicked
        """
        self.root = root
        self.root.title("Hand Gesture Tic Tac Toe + Brightness Control")
        self.root.configure(bg="#1E1E1E")
        self.root.resizable(False, False)
        self.root.geometry("1100x850")

        # Store callbacks — UI does not inspect or call these directly
        self._cb_start = on_start
        self._cb_stop  = on_stop
        self._cb_reset = on_reset
        self._cb_quit  = on_quit

        # Build widget tree
        self._build_title()
        self._build_guide_bar()
        self._build_video_area()
        self._build_info_row()
        self._build_buttons()

    # ──────────────────────────────────────────────────────
    #   PRIVATE — widget constructors
    # ──────────────────────────────────────────────────────

    def _build_title(self):
        """App title at the very top."""
        Label(
            self.root,
            text="Hand Gesture Tic Tac Toe + Brightness Control",
            font=("Segoe UI", 24, "bold"),
            bg="#1E1E1E", fg="#00E5FF", pady=15
        ).pack(fill="x")

    def _build_guide_bar(self):
        """Golden hint strip — gesture cheat-sheet for the user."""
        Label(
            self.root,
            text=(
                "🤏PINCH = Place Mark    |    "
                "✋OPEN PALM = Brightness UP    |    "
                "✊FIST = Brightness DOWN"
            ),
            font=("Arial", 10),
            bg="#2C2C2C", fg="#FFD700", pady=5
        ).pack(fill="x")

    def _build_video_area(self):
        """Label widget that shows the live webcam feed."""
        self.video_label = Label(
            self.root, bg="black",
            highlightthickness=2,
            highlightbackground="#00E5FF"
        )
        self.video_label.pack(pady=6)

    def _build_info_row(self):
        """
        Horizontal row with:
          LEFT  — game status  (whose turn / winner)
          RIGHT — brightness % value
          BELOW — current gesture name
        """
        info_frame = Frame(self.root, bg="#1E1E1E")
        info_frame.pack(fill="x", padx=20, pady=4)

        self.status_label = Label(
            info_frame,
            text="Press Start to begin",
            font=("Arial", 14, "bold"),
            bg="#1E1E1E", fg="#4FC3F7", anchor="w"
        )
        self.status_label.pack(side="left", expand=True, fill="x")

        self.brightness_label = Label(
            info_frame,
            text="Brightness: 50%",
            font=("Arial", 14, "bold"),
            bg="#1E1E1E", fg="#FFD700", anchor="e"
        )
        self.brightness_label.pack(side="right")

        self.gesture_label = Label(
            self.root,
            text="Gesture: --",
            font=("Arial", 11),
            bg="#1E1E1E", fg="#A5D6A7"
        )
        self.gesture_label.pack()
        
        

    def _build_buttons(self):
        """Four action buttons: Start · Stop · Restart · Quit."""
        btn_frame = Frame(self.root, bg="#1E1E1E")
        btn_frame.pack(pady=10)

        specs = [
            ("▶ Start",   self._cb_start, "#2196F3", "white"),
            ("⏸ Stop",    self._cb_stop,  "#FFC107", "black"),
            ("↺ Restart", self._cb_reset, "#4CAF50", "white"),
            ("✕ Quit",    self._cb_quit,  "#f44336", "white"),
        ]
        for i, (label, cmd, bg, fg) in enumerate(specs):
            Button(
                btn_frame, text=label, command=cmd,
                font=("Arial", 13), bg=bg, fg=fg,
                relief="flat", width=11,
                activebackground=bg, activeforeground=fg
            ).grid(row=0, column=i, padx=8)

    # ──────────────────────────────────────────────────────
    #   PUBLIC — update methods called by AppController
    # ──────────────────────────────────────────────────────

    def show_frame(self, img_rgb) -> None:
        """
        Render a new video frame in the window.

        Parameters
        ----------
        img_rgb : np.ndarray
            RGB image array (already converted from OpenCV BGR).
            Called by AppController every 10 ms.
        """
        imgtk = ImageTk.PhotoImage(Image.fromarray(img_rgb))
        # Must store a reference — Python GC would collect it otherwise
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)

    def set_status(self, text: str, color: str = "#4FC3F7") -> None:
        """Update the game-status label (left side of info row)."""
        self.status_label.config(text=text, fg=color)

    def set_brightness(self, value: int) -> None:
        """Update the brightness percentage label (right side of info row)."""
        self.brightness_label.config(text=f"Brightness: {value}%")

    def set_gesture(self, text: str, color: str = "#A5D6A7") -> None:
        """Update the gesture-name label (below info row)."""
        self.gesture_label.config(text=f"Gesture: {text}", fg=color)
        
    def set_score(self, x_score=0, o_score=0, draws=0):
        self.score_label.config(text=f"🏆 X: {x_score}    O: {o_score}    Draws: {draws}")   
