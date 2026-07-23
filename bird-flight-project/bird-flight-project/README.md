# 🦅 Bird Flight — Hand Gesture Controlled Game

> Control a flying bird in a forest using only your hand! No keyboard. No mouse. Just gestures in front of your webcam.

---

## 🗂️ Project Structure

```
bird-flight-project/
│
├── backend/                        ← Python code that runs the game
│   ├── Bird-Flight-Inference.py    ← Main game file (all the logic lives here)
│   └── requirements.txt            ← List of Python libraries to install
│
├── frontend/                       ← Visual assets used in the game
│   ├── bird-image.png              ← The bird sprite (transparent PNG)
│   └── forest-image.png            ← The forest background image
│
└── README.md                       ← This file — full project explanation
```

---

## 🧠 What Is This Project?

This is a **computer vision game** — a game that uses your **webcam camera** to watch your hand and react to it in real time.

Here's the big picture of how it works:

```
Your Hand
   ↓
Webcam captures video
   ↓
MediaPipe detects hand landmarks (21 points on your hand)
   ↓
Code checks: is thumb close to index finger? (= pinch = flap!)
             where is the index finger pointing? (= left/right control)
   ↓
Bird moves based on gestures + gravity physics
   ↓
OpenCV draws the forest + bird on screen
```

---

## 🕹️ How to Play

| Gesture | Action |
|---|---|
| **Pinch** (touch thumb + index finger) | Bird flaps **upward** |
| **Move index finger left/right** | Bird glides **left or right** |
| Press **R** on keyboard | Reset bird to starting position |
| Press **Q** on keyboard | Quit the game |

**Screen wrapping:** If the bird flies off the left edge, it appears on the right — and vice versa. Same for top and bottom.

---

## ⚙️ How to Set Up & Run

### Step 1 — Install Python 3.12

1. Go to [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Download **Python 3.12** for your operating system
3. During installation, **tick the box** that says ✅ `Add Python 3.12 to PATH`
4. Click "Install Now" and wait

To check it worked, open a terminal/command prompt and type:
```
python --version
```
You should see something like `Python 3.12.x`

---

### Step 2 — Install VS Code (optional but recommended)

1. Go to [https://code.visualstudio.com/](https://code.visualstudio.com/)
2. Download and install VS Code
3. Open VS Code, click the Extensions icon (left sidebar), search **Python** by Microsoft, and install it

---

### Step 3 — Open the Project Folder

1. Open the `bird-flight-project` folder on your computer
2. Open a terminal/command prompt **inside that folder**
   - On Windows: click the folder path bar at the top, type `cmd`, press Enter
   - Or in VS Code: go to Terminal → New Terminal

---

### Step 4 — Install the Required Libraries

In the terminal, navigate into the `backend` folder and run:

```bash
cd backend
pip install -r requirements.txt
```

This installs three libraries:
- **opencv-python** — reads the webcam and shows windows
- **mediapipe** — detects your hand
- **numpy** — does the math (distances, positions, physics)

---

### Step 5 — Run the Game

Still inside the `backend` folder, run:

```bash
python Bird-Flight-Inference.py
```

Two windows will open:
1. **Bird Flight - Forest Controlled** — the main game scene
2. **Hand Tracking View** — shows what your webcam sees + hand landmarks drawn on it

---

## 📁 File-by-File Explanation

### `backend/Bird-Flight-Inference.py`

This is the **entire brain of the game**. Here's what each part does:

| Section | What it does |
|---|---|
| **Settings block** (top) | Easy-to-change values like gravity strength, flap power, bird size |
| `overlay_png_alpha()` | Draws the bird (transparent PNG) on top of the forest image |
| `main()` | The main game loop — runs ~30 times per second |
| **Webcam setup** | Opens your camera and reads frames |
| **Image loading** | Loads bird + forest PNG files |
| **MediaPipe hands** | Sets up the AI hand detector |
| **Game loop** | Every frame: detect hand → update bird position → draw scene |
| **Hand tracking logic** | Finds thumb tip (landmark 4) and index tip (landmark 8), measures distance |
| **Pinch detection** | If thumb+index distance < threshold → trigger flap |
| **Physics** | Gravity pulls bird down every frame; flap impulse pushes it up |
| **Screen wrapping** | If bird goes off edge, teleport to opposite side |
| **Rendering** | Draw forest background, then bird on top, then HUD text |
| **Key controls** | Q = quit, R = reset |

---

### `backend/requirements.txt`

A simple list of Python packages this project needs. Running `pip install -r requirements.txt` reads this file and installs everything automatically.

```
opencv-python   ← computer vision library (webcam + drawing)
mediapipe       ← Google's AI hand tracking library
numpy           ← fast math library (arrays, distances)
```

---

### `frontend/bird-image.png`

A PNG image of a bird **with a transparent background** (called an RGBA image — Red, Green, Blue + Alpha/transparency). The transparency is important so the bird looks like it's flying in the forest, not in a white box.

---

### `frontend/forest-image.png`

The background image that fills the game window. It's resized automatically to fit your screen resolution when the game starts.

---

## 🔬 How the AI Hand Tracking Works

MediaPipe detects **21 landmarks** (numbered points) on your hand. Each landmark has an (x, y) position as a fraction of the image size (so 0.5 = middle of screen).

```
Key landmarks used in this project:
  [4]  = Thumb tip
  [8]  = Index finger tip
```

**Pinch detection:**
```
pinch_distance = distance between landmark[4] and landmark[8]
normalized     = pinch_distance ÷ screen_diagonal

if normalized < 0.06 → pinch detected → FLAP!
```

**Horizontal control:**
```
bird_target_x = landmark[8].x × screen_width
```
The bird smoothly follows this using "lerp" (linear interpolation) — it doesn't jump instantly, it eases toward the target position each frame.

---

## ⚡ Physics Explained Simply

Every single frame (about 30 per second), the game does this:

```
1. Add GRAVITY to the bird's vertical speed (bird_vy += 0.7)
   → bird accelerates downward, just like real gravity

2. If pinch detected → add FLAP_IMPULSE (bird_vy -= 10.5)
   → negative = upward, so the bird shoots up

3. Clamp speed: bird can't fall faster than MAX_FALL_SPEED
   → prevents the bird from flying off-screen instantly

4. Update position: bird_y += bird_vy
```

This creates a **Flappy Bird-like feel** — you have to keep pinching to stay up, because gravity is always pulling the bird down.

---

## 💡 Tips for Best Performance

- **Good lighting** on your hand makes detection much more accurate
- Keep your **hand clearly visible** to the webcam — don't cover it with other objects
- A **plain background** behind your hand (like a wall) works better than a busy background
- If the game feels laggy, make sure no other heavy programs are running

---
Hold your hand open and clearly visible to the webcam before starting
Play in a well-lit room — lighting affects how accurately your hand is detected
Watch the Hand Tracking window to confirm your hand is being detected (you'll see a skeleton drawn on your hand)
Gravity pulls the bird down constantly — keep pinching to stay airborne, just like Flappy Bird!
If the bird flies off any edge of the screen, it reappears from the opposite side — this is intentional!

## 🚀 Ideas to Extend This Project

Once you understand the basics, here are things you could add:

- 🎯 **Obstacles** — add moving pipes or trees the bird must dodge
- 🏆 **Score counter** — count how long the bird survives
- 🔊 **Sound effects** — play a flap sound on pinch using `pygame`
- 🐦 **Multiple birds** — track two hands and control two birds
- 🎨 **Different backgrounds** — swap forest for sky, ocean, cave
- 📊 **Difficulty levels** — increase gravity over time

---

## 🛠️ Technologies Used

| Library | Version | Purpose |
|---|---|---|
| Python | 3.12 | Programming language |
| OpenCV (`cv2`) | Latest | Webcam access, image drawing, window display |
| MediaPipe | Latest | AI hand landmark detection |
| NumPy | Latest | Fast math — distances, array operations, clipping |

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| "Cannot open webcam" | Make sure no other app is using your camera; try changing `VIDEO_SOURCE = 1` |
| "Bird image not found" | Check that `frontend/bird-image.png` exists and the path in the code is correct |
| Hand not detected | Improve lighting, keep hand fully in frame, clean camera lens |
| Game is slow/laggy | Close other apps, lower your screen resolution |
| `pip` not found | Make sure Python was installed with "Add to PATH" checked |

---

*Built with MediaPipe, OpenCV, and NumPy — no game engine required!*
