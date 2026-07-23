# Hand Gesture Tic Tac Toe + Brightness Control

A real-time AI-powered desktop application where you play Tic Tac Toe
and control screen brightness using only your hand gestures — no mouse,
no keyboard required.

---

## Project Structure

```
Tic_Tac_Toe_Gesture_BRI/
│
├── client/
│   └── index.html              ← Frontend web page (served by Flask)
│
├── server/
│   ├── main.py                 ← CONTROLLER  — entry point, connects all layers
│   ├── game_logic.py           ← BACKEND     — game rules, board, winner check
│   ├── gesture_engine.py       ← BACKEND     — MediaPipe hand detection, brightness
│   ├── ui.py                   ← FRONTEND    — Tkinter desktop window
│   ├── app.py                  ← FLASK SERVER — serves client, launches main.py
│   └── requirements.txt        ← Python dependencies
│
└── README.md                   ← This file
```

---

## Architecture — How the Files Connect

```
┌─────────────────────┐
│   game_logic.py     │  BACKEND  — game rules only
│   (GameLogic)       │  No UI. No camera. No MediaPipe.
└──────────┬──────────┘
           │  place_mark() / reset() / get_board()
           ▼
┌─────────────────────┐
│     main.py         │  CONTROLLER — connects all 3 layers
│  (AppController)    │  Only file that imports all others
└──────────┬──────────┘
           │  process_frame() / confirm_pinch()
┌──────────┴──────────┐
│  gesture_engine.py  │  BACKEND  — AI hand detection only
│  (GestureEngine)    │  No game rules. No Tkinter.
└─────────────────────┘
           │  show_frame() / set_status() / set_gesture()
┌──────────┴──────────┐
│      ui.py          │  FRONTEND — Tkinter window only
│     (AppUI)         │  No game rules. No camera.
└─────────────────────┘
```

**Golden Rule:** `game_logic`, `gesture_engine`, and `ui` never import
each other. All communication passes through `main.py` (AppController).

---

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| AI Model   | Google MediaPipe Hands              |
| Video      | OpenCV (cv2)                        |
| Desktop UI | Tkinter + Pillow (ImageTk)          |
| Web UI     | HTML + CSS + Vanilla JavaScript     |
| Web Server | Flask + Flask-CORS                  |
| Brightness | screen-brightness-control           |
| Math       | NumPy, math.hypot (Pythagorean)     |

---

## Hand Gestures

| Gesture             | How to do it                             | Action               |
|---------------------|------------------------------------------|----------------------|
| **Pinch**           | Bring thumb + index fingertip together   | Place X or O on board |
| **Open Palm**       | Spread all 5 fingers wide               | Brightness +5%       |
| **Fist**            | Close all fingers into a fist           | Brightness −5%       |
| **Index Finger**    | Point at a grid cell                    | Select/hover cell     |

- Cooldown between moves: **0.8 seconds**
- Pinch threshold: index–thumb distance **< 35 pixels** (averaged over 5 frames)
- Brightness range: **0% to 100%**, changes in 5% steps

---

## Setup and Installation

### Step 1 — Install Python 3.10 or 3.12

Download from https://www.python.org/downloads/  
During installation, check **"Add Python to PATH"**

### Step 2 — Install dependencies

Open Command Prompt in the `server/` folder and run:

```
pip install -r requirements.txt
```

Or install manually:

```
pip install opencv-python mediapipe==0.10.21 numpy pillow screen-brightness-control flask flask-cors
```

---

## How to Run

### Option A — Run the Python desktop app directly (recommended)

```
cd server
python main.py
```

A dark Tkinter window opens. Click **▶ Start** and hold your hand in
front of the webcam.

---

### Option B — Run via the Flask web server + browser frontend

**Step 1:** Start the Flask server

```
cd server
python app.py
```

**Step 2:** Open your browser at:

```
http://localhost:5000
```

**Step 3:** Click **▶ Start Game** on the webpage.  
This launches `main.py` as a subprocess — the Tkinter game window opens.

**Step 4:** Use the browser page for the gesture guide and info.  
Use the Python window to actually play the game.

---

## How to Play

1. Run the app (Option A or B above)
2. Click **▶ Start** in the Tkinter window
3. Hold your hand in front of the webcam (30–50 cm away)
4. Raise your **index finger** — a cyan highlight shows the selected cell
5. **Pinch** thumb + index to place your X or O
6. Wait 0.8 seconds, then make your next move
7. Player 2 takes their turn — they also point and pinch
8. First player to get **3 in a row** (row / column / diagonal) wins
9. If all 9 cells fill up with no winner → **Draw**
10. Click **↺ Restart** to play again

---

## How Brightness Control Works

1. When your hand is **not** pinching, the system counts extended fingers
2. Readings are smoothed over the last **5 frames** to avoid jitter
3. A **0.8-second cooldown** prevents rapid changes
4. **Fist (0 fingers)** → `brightness = brightness - 5`  
   **Open Palm (5 fingers)** → `brightness = brightness + 5`
5. Value is clamped between **0 and 100**
6. `screen_brightness_control.set_brightness(value)` applies it to the real screen
7. The yellow bar on the video feed and the label in the window update instantly

> Note: Real brightness control requires compatible hardware.
> The on-screen bar always works regardless of hardware support.

---

## Troubleshooting

| Problem                                      | Fix                                                                 |
|----------------------------------------------|---------------------------------------------------------------------|
| `AttributeError: module 'mediapipe' has no attribute 'solutions'` | Run `pip install mediapipe==0.10.21` |
| Camera not opening / black screen            | Change `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)` in `main.py` |
| Pinch not registering                         | Improve lighting; try changing threshold from `35` to `45` in `gesture_engine.py` |
| Brightness not changing on screen             | Your monitor may not support software brightness control — the bar still works |
| `ModuleNotFoundError: No module named 'PIL'`  | Run `pip install pillow`                                            |
| Flask server not starting                     | Run `pip install flask flask-cors`                                  |

---

## File Descriptions

### `server/game_logic.py` — Backend (Game Brain)
- `GameLogic` class
- Stores and manages the 3×3 board as a Python list
- `place_mark(row, col)` — validates and places a mark, returns outcome string
- `_check_winner()` — checks all 8 winning lines (3 rows, 3 cols, 2 diagonals)
- `reset()` — clears board for a new game
- **No imports of cv2, tkinter, or mediapipe**

### `server/gesture_engine.py` — Backend (AI Eyes)
- `GestureEngine` class
- Initializes MediaPipe Hands with 75% confidence thresholds
- `process_frame(frame)` — processes one BGR frame, returns result dictionary
- Pinch detected when Euclidean distance between landmarks 4 and 8 < 35px (averaged over 5 frames)
- `_count_fingers()` — thumb uses X axis, other 4 fingers use Y axis comparison
- Smooths gesture history over 5 frames using `collections.Counter`
- **No imports of tkinter or game_logic**

### `server/ui.py` — Frontend (Tkinter Window)
- `AppUI` class
- Builds title, guide bar, video label, status/brightness labels, and 4 buttons
- Receives `on_start`, `on_stop`, `on_reset`, `on_quit` callbacks at construction
- `show_frame(img_rgb)` — renders numpy array as Tkinter PhotoImage
- `set_status()`, `set_brightness()`, `set_gesture()` — update labels
- **No imports of cv2, mediapipe, or game_logic**

### `server/main.py` — Controller (The Manager)
- `AppController` class
- Imports all three other modules
- `update_loop()` — runs every 10ms via `root.after()`
- Draws grid, X/O marks, and brightness bar using OpenCV
- Passes gesture results from `GestureEngine` to `GameLogic`
- Passes display data from `GameLogic` + `GestureEngine` to `AppUI`

### `server/app.py` — Flask Web Server
- Serves `client/index.html` at `GET /`
- `POST /start_game` — launches `main.py` as subprocess
- `POST /stop_game` — terminates the subprocess
- `GET /health` — health check endpoint

### `client/index.html` — Web Frontend
- Dark neon themed single-page HTML/CSS/JS
- Gesture guide, architecture overview, step-by-step instructions
- Start / Stop buttons that call Flask API endpoints via `fetch()`

---

## Integration Flow Diagram

```
Browser (client/index.html)
      |
      |  POST /start_game
      ▼
Flask Server (app.py)
      |
      |  subprocess.Popen(['python', 'main.py'])
      ▼
AppController (main.py)
      |                          |
      | process_frame(frame)     | place_mark(row, col)
      ▼                          ▼
GestureEngine              GameLogic
(gesture_engine.py)        (game_logic.py)
      |                          |
      |    result dict           |  outcome string
      └──────────┬───────────────┘
                 |
                 | show_frame() / set_status() / set_gesture()
                 ▼
             AppUI (ui.py)
         [Tkinter Window]
```

---

## Credits

Built using:
- **Google MediaPipe** — AI hand landmark detection
- **OpenCV** — real-time video processing and frame drawing
- **Tkinter** — Python desktop GUI framework
- **Flask** — lightweight Python web server
- **screen-brightness-control** — cross-platform brightness API
