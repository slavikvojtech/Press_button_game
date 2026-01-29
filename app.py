import json
from pathlib import Path
from flask import Flask, render_template, request, session, redirect, url_for, jsonify

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"

LEADERBOARD_FILE = Path("leaderboard.json")


def load_leaderboard() -> dict[str, int]:
    if not LEADERBOARD_FILE.exists():
        return {}
    try:
        data = json.loads(LEADERBOARD_FILE.read_text(encoding="utf-8"))
        return {str(k): int(v) for k, v in data.items()}
    except Exception:
        return {}


def save_leaderboard(data: dict[str, int]) -> None:
    LEADERBOARD_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/favicon.ico")
def favicon():
    return ("", 204)


@app.route("/click", methods=["POST"])
def click():
    return "ok"


@app.route("/set-name", methods=["POST"])
def set_name():
    name = request.form.get("name", "").strip()
    if not name:
        return "Name is required", 400
    session["player_name"] = name
    return redirect(url_for("game"))


@app.route("/game")
def game():
    name = session.get("player_name")
    if not name:
        return redirect(url_for("home"))
    return render_template("game.html", name=name)


@app.route("/submit-score", methods=["POST"])
def submit_score():
    name = session.get("player_name")
    if not name:
        return "No player name in session", 400

    score = int(request.form.get("score", 0))

    leaderboard = load_leaderboard()

    # Update player's best score
    previous_best = leaderboard.get(name, 0)
    if score > previous_best:
        leaderboard[name] = score
        save_leaderboard(leaderboard)

    best_score = leaderboard.get(name, 0)

    # Compute top score
    top_score = max(leaderboard.values(), default=0)

    # Compute rank (1 = best)
    sorted_players = sorted(
        leaderboard.items(),
        key=lambda item: item[1],
        reverse=True
    )

    rank = 1
    for i, (player, s) in enumerate(sorted_players, start=1):
        if player == name:
            rank = i
            break

        return jsonify({
            "name": name,
            "score": score,
            "best_score": best_score,
            "rank": rank,
            "top_score": top_score
        })


# Debug helper (you can remove later)
print(app.url_map)

if __name__ == "__main__":
    app.run(debug=True)
