# ============================================================
#   FILE: game_logic.py
#   ROLE: BACKEND — Pure game rules. No UI. No camera.
#
#   Responsibilities:
#     - Maintain the 3x3 board state
#     - Track whose turn it is (X or O)
#     - Validate moves
#     - Check all 8 winning lines
#     - Detect draws
#
#   This file has ZERO knowledge of:
#     - Tkinter / any UI framework
#     - OpenCV or cameras
#     - MediaPipe or gestures
# ============================================================


class GameLogic:
    """
    Pure game brain — completely separated from UI and camera.
    Can be tested, reused, or replaced independently.
    """

    def __init__(self):
        # board[row][col] = '' | 'X' | 'O'
        self.board          = [['' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'   # X always goes first
        self.game_over      = False

    # ──────────────────────────────────────────────────────
    #   PUBLIC API  (called by main.py / AppController)
    # ──────────────────────────────────────────────────────

    def place_mark(self, row: int, col: int) -> str:
        """
        Attempt to place the current player's mark at (row, col).

        Returns
        -------
        'placed'   – move accepted; turn switched
        'invalid'  – cell occupied, out of bounds, or game already over
        'X wins'   – X just completed a winning line
        'O wins'   – O just completed a winning line
        'Draw'     – all 9 cells filled with no winner
        """
        if self.game_over:
            return 'invalid'
        if not (0 <= row < 3 and 0 <= col < 3):
            return 'invalid'
        if self.board[row][col] != '':
            return 'invalid'

        self.board[row][col] = self.current_player

        winner = self._check_winner()
        if winner == 'Draw':
            self.game_over = True
            return 'Draw'
        if winner:
            self.game_over = True
            return f'{winner} wins'

        # Switch turn
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return 'placed'

    def reset(self) -> None:
        """Clear the board and restart from scratch."""
        self.board          = [['' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_over      = False

    def get_board(self) -> list:
        """Return a safe copy of the board (prevents external mutation)."""
        return [row[:] for row in self.board]

    # ──────────────────────────────────────────────────────
    #   PRIVATE HELPERS  (internal only)
    # ──────────────────────────────────────────────────────

    def _check_winner(self):
        """
        Scan all 8 possible winning combinations.

        Returns 'X', 'O', 'Draw', or None.
        """
        b = self.board

        # 3 rows
        for row in b:
            if row[0] != '' and row[0] == row[1] == row[2]:
                return row[0]

        # 3 columns
        for c in range(3):
            if b[0][c] != '' and b[0][c] == b[1][c] == b[2][c]:
                return b[0][c]

        # Diagonal: top-left → bottom-right
        if b[0][0] != '' and b[0][0] == b[1][1] == b[2][2]:
            return b[0][0]

        # Diagonal: top-right → bottom-left
        if b[0][2] != '' and b[0][2] == b[1][1] == b[2][0]:
            return b[0][2]

        # Draw check
        if all(b[r][c] != '' for r in range(3) for c in range(3)):
            return 'Draw'

        return None  # game still in progress
