import threading
import webbrowser
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory

from game import UltimateXOGame

BASE_DIR = Path(__file__).parent

app = Flask(__name__)
game = UltimateXOGame()


@app.route("/")
def index():
    # send_from_directory ולא render_template, כי ה-CSS מכיל {# שג'ינג'ה מפרשת כהערה
    return send_from_directory(BASE_DIR, "game.html")


@app.route("/api", methods=["POST"])
def api_route():
    data = request.get_json() or {}
    action = data.get("action")

    if action == "new":
        mode = data.get("mode", "pvp")
        difficulty = data.get("diff", "easy")
        return jsonify(game.new_game(mode, difficulty))

    if action == "move":
        try:
            row = int(data["row"])
            col = int(data["col"])
        except (KeyError, TypeError, ValueError):
            return jsonify({"error": "row and col must be integers"}), 400
        ok, state = game.play_move(row, col)
        return jsonify({"ok": ok, "state": state})

    if action == "ai_move":
        return jsonify({"state": game.play_ai_move()})

    if action == "timeout_move":
        ok, state = game.play_timeout_move()
        return jsonify({"ok": ok, "state": state})

    if action == "pause":
        return jsonify(game.toggle_pause())

    if action == "power":
        return jsonify(game.toggle_power())

    if action == "reset_scores":
        return jsonify(game.reset_scores())

    return jsonify({"error": "unknown action"}), 400


def run(host="127.0.0.1", port=5000):
    url = f"http://localhost:{port}"
    threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    print(f"\nX O 9x9 -> {url}")
    print("Press Ctrl+C to stop\n")
    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    run()
