# ============================================================
#   FILE: app.py
#   ROLE: Flask Web Server — Backend API
#
#   Responsibilities:
#     - Serve the frontend HTML page (client/index.html)
#     - Expose REST API endpoints to start / stop the game
#     - Launch and terminate main.py as a subprocess
#     - Health check endpoint for connectivity testing
#
#   Endpoints:
#     GET  /              → serves client/index.html
#     POST /start_game    → launches main.py subprocess
#     POST /stop_game     → terminates main.py subprocess
#     GET  /health        → returns {"status": "healthy"}
#
#   Run this file to start the web server:
#     python app.py
#   Then open: http://localhost:5000
# ============================================================

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import subprocess
import os
import sys

app = Flask(__name__)
CORS(app)   # Allow cross-origin requests from the frontend

# ── Path configuration ────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))   # /server
CLIENT_DIR = os.path.join(BASE_DIR, '..', 'client')       # /client
SCRIPT     = os.path.join(BASE_DIR, 'main.py')            # /server/main.py

# ── Global process handle ─────────────────────────────────
game_process = None


# ── Routes ────────────────────────────────────────────────

@app.route('/')
def index():
    """Serve the frontend HTML page."""
    return send_from_directory(os.path.abspath(CLIENT_DIR), 'index.html')


@app.route('/start_game', methods=['POST'])
def start_game():
    """Launch the Tic Tac Toe gesture game as a subprocess."""
    global game_process

    if game_process is not None and game_process.poll() is None:
        return jsonify({
            'status' : 'already_running',
            'message': 'Game is already running.'
        }), 200

    try:
        game_process = subprocess.Popen(
            [sys.executable, SCRIPT],
            cwd=BASE_DIR
        )
        return jsonify({
            'status' : 'started',
            'message': 'Game started successfully.'
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/stop_game', methods=['POST'])
def stop_game():
    """Terminate the running game subprocess."""
    global game_process

    if game_process is None or game_process.poll() is not None:
        return jsonify({
            'status' : 'not_running',
            'message': 'No game is currently running.'
        }), 200

    try:
        game_process.terminate()
        game_process.wait(timeout=5)
        game_process = None
        return jsonify({
            'status' : 'stopped',
            'message': 'Game stopped successfully.'
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check — confirms server is running."""
    return jsonify({'status': 'healthy'}), 200


# ── Entry point ───────────────────────────────────────────
if __name__ == '__main__':
    print("=" * 55)
    print("  Hand Gesture Tic Tac Toe — Flask Server")
    print("  Open your browser at: http://localhost:5000")
    print("=" * 55)
    app.run(debug=True, port=5000)
