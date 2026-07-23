# ============================================================
#   FILE: main.py
#   ROLE: CONTROLLER — Connects frontend and backend layers.
#
#   Architecture
#   ─────────────────────────────────────────────────────────
#
#     ┌────────────────────┐
#     │   game_logic.py    │  BACKEND  — game rules only
#     └────────┬───────────┘
#              │  place_mark() / reset() / get_board()
#              ▼
#     ┌────────────────────┐
#     │     main.py        │  CONTROLLER — connects all layers
#     │  (AppController)   │
#     └────────┬───────────┘
#              │  process_frame() / confirm_pinch()
#     ┌────────┴───────────┐
#     │ gesture_engine.py  │  BACKEND  — hand detection only
#     └────────────────────┘
#              │  show_frame() / set_status() / set_gesture()
#     ┌────────┴───────────┐
#     │       ui.py        │  FRONTEND — Tkinter window only
#     └────────────────────┘
#
#   Golden rule
#   ─────────────────────────────────────────────────────────
#   game_logic, gesture_engine, and ui NEVER import each other.
#   All inter-layer communication goes through AppController.
#
#   Main loop (update_loop — runs every 10 ms)
#   ─────────────────────────────────────────────────────────
#   1.  Read webcam frame
#   2.  Flip + resize frame
#   3.  gesture_engine.process_frame()  → get gesture result dict
#   4.  If gesture == 'pinch' → game.place_mark()  → get outcome
#   5.  Draw grid + X/O marks + brightness bar on frame (OpenCV)
#   6.  Highlight hovered grid cell
#   7.  ui.show_frame()       → display frame in Tkinter window
#   8.  ui.set_status/brightness/gesture()  → update labels
#   9.  Schedule next loop in 10 ms via root.after()
# ============================================================

import cv2
import tkinter as tk

from game_logic     import GameLogic       # BACKEND — game rules
from gesture_engine import GestureEngine   # BACKEND — hand detection
from ui             import AppUI           # FRONTEND — Tkinter window


class AppController:
    """
    Controller layer — the only class that knows about all three
    other modules. Orchestrates data flow between them.
    """

    CELL_SIZE = 200   # each grid cell = 200 × 200 pixels

    def __init__(self, root: tk.Tk):
        self.root    = root
        self.running = False

        # Instantiate BACKEND layers
        self.game   = GameLogic()
        self.engine = GestureEngine(self.CELL_SIZE)

        # Open default webcam
        self.cap = cv2.VideoCapture(0)

        # Instantiate FRONTEND, injecting button callbacks
        # AppUI does not know what these functions do.
        self.ui = AppUI(
            root     = root,
            on_start = self.start_game,
            on_stop  = self.stop_game,
            on_reset = self.reset_game,
            on_quit  = self.quit_game,
        )

    # ──────────────────────────────────────────────────────
    #   MAIN LOOP
    # ──────────────────────────────────────────────────────

    def update_loop(self) -> None:
        """
        Heartbeat method — scheduled recursively every 10 ms.
        Implements the 9-step pipeline described in the header.
        """
        if not self.running:
            return

        # Step 1–2: Read and prepare webcam frame
        success, frame = self.cap.read()
        if not success:
            self.root.after(10, self.update_loop)
            return

        frame = cv2.flip(frame, 1)                                      # mirror
        frame = cv2.resize(frame, (self.CELL_SIZE * 3, self.CELL_SIZE * 3))  # 600×600

        # Step 3: Hand detection + gesture recognition (BACKEND)
        result = self.engine.process_frame(frame)

        # Step 4: Handle pinch → place mark (BACKEND game logic)
        if result['hand_found'] and not self.game.game_over:
            if result['gesture'] == 'pinch' and result['pinch_ready']:
                outcome = self.game.place_mark(
                    result['finger_row'], result['finger_col']
                )
                self._handle_outcome(outcome)

        # Step 5: Draw grid, marks, and brightness bar onto frame
        self._draw_grid(frame)
        self._draw_moves(frame)
        self._draw_brightness_bar(frame, result['brightness'])

        # Step 6: Highlight the grid cell under the index finger
        if result['hand_found'] and not self.game.game_over:
            r, c = result['finger_row'], result['finger_col']
            if 0 <= r < 3 and 0 <= c < 3:
                cv2.rectangle(
                    frame,
                    (c * self.CELL_SIZE,       r * self.CELL_SIZE),
                    ((c + 1) * self.CELL_SIZE, (r + 1) * self.CELL_SIZE),
                    (0, 255, 255), 3
                )

        # Step 7: Send processed frame to FRONTEND
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.ui.show_frame(img_rgb)

        # Step 8: Update FRONTEND labels
        self.ui.set_brightness(result['brightness'])
        gesture_color = (
            "#FF6B6B" if result['gesture'] == 'fist'   else
            "#00FF88" if result['gesture'] == 'palm'   else
            "#A5D6A7"
        )
        self.ui.set_gesture(result['gesture_text'], gesture_color)

        # Step 9: Schedule next iteration
        self.root.after(10, self.update_loop)

    # ──────────────────────────────────────────────────────
    #   OUTCOME HANDLER
    # ──────────────────────────────────────────────────────

    def _handle_outcome(self, outcome: str) -> None:
        """Translate game_logic outcome into UI status updates."""
        if outcome == 'placed':
            self.engine.confirm_pinch()
            self.ui.set_status(
                f"Player {self.game.current_player}'s turn", "#4FC3F7"
            )
        elif outcome in ('X wins', 'O wins'):
            self.engine.confirm_pinch()
            self.ui.set_status(f"Player {outcome[0]} WINS!", "orange")
        elif outcome == 'Draw':
            self.engine.confirm_pinch()
            self.ui.set_status("It's a Draw!", "orange")
        # 'invalid' — silently ignored

    # ──────────────────────────────────────────────────────
    #   OPENCV DRAWING HELPERS
    # ──────────────────────────────────────────────────────

    def _draw_grid(self, frame) -> None:
        """Overlay white 3×3 grid lines on the frame."""
        sz = self.CELL_SIZE
        for i in range(1, 3):
            cv2.line(frame, (sz * i, 0),   (sz * i, sz * 3), (255, 255, 255), 3)
            cv2.line(frame, (0, sz * i),   (sz * 3, sz * i), (255, 255, 255), 3)

    def _draw_moves(self, frame) -> None:
        """
        Render X (red diagonal lines) and O (green circles)
        for every occupied cell, sourced from GameLogic.
        """
        sz    = self.CELL_SIZE
        board = self.game.get_board()
        for row in range(3):
            for col in range(3):
                cx = col * sz + sz // 2
                cy = row * sz + sz // 2
                if board[row][col] == 'X':
                    cv2.line(frame, (cx - 40, cy - 40), (cx + 40, cy + 40), (0, 0, 255), 6)
                    cv2.line(frame, (cx + 40, cy - 40), (cx - 40, cy + 40), (0, 0, 255), 6)
                elif board[row][col] == 'O':
                    cv2.circle(frame, (cx, cy), 50, (0, 255, 0), 6)

    def _draw_brightness_bar(self, frame, brightness: int) -> None:
        """Vertical yellow progress bar on the right edge of the frame."""
        total = self.CELL_SIZE * 3
        bx    = total - 28
        bt, bb = 16, total - 16
        bh    = bb - bt

        cv2.rectangle(frame, (bx, bt),   (bx + 16, bb), (20, 20, 30), -1)
        fill_h = int(bh * brightness / 100)
        if fill_h > 0:
            cv2.rectangle(frame, (bx, bb - fill_h), (bx + 16, bb), (0, 215, 255), -1)
        cv2.rectangle(frame, (bx, bt), (bx + 16, bb), (100, 100, 100), 1)
        cv2.putText(frame, f"{brightness}%",
                    (bx - 4, bt - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 215, 255), 1)

    # ──────────────────────────────────────────────────────
    #   BUTTON CALLBACKS  (injected into AppUI)
    # ──────────────────────────────────────────────────────

    def start_game(self) -> None:
        """Begin the update loop."""
        if not self.running:
            self.running = True
            self.ui.set_status(
                f"Player {self.game.current_player}'s turn", "#4FC3F7"
            )
            self.update_loop()

    def stop_game(self) -> None:
        """Pause the update loop."""
        self.running = False
        self.ui.set_status("Game Paused", "red")

    def reset_game(self) -> None:
        """Reset game state and UI."""
        self.game.reset()
        self.ui.set_status(
            f"Player {self.game.current_player}'s turn", "#4FC3F7"
        )

    def quit_game(self) -> None:
        """Release all resources and close the window."""
        self.running = False
        self.engine.release()
        self.cap.release()
        cv2.destroyAllWindows()
        self.root.destroy()


# ──────────────────────────────────────────────────────────
#   ENTRY POINT
# ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = AppController(root)
    root.mainloop()
