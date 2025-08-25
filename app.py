# app.py
from flask import Flask, render_template, session, request, jsonify
from boggle import Boggle

with open("words.txt") as f:
    WORDS = {w.strip().lower() for w in f if w.strip()}

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret"  # needed for session

boggle_game = Boggle()


@app.get("/")
def show_board():
    """Show board on homepage and save it to session."""
    board = boggle_game.make_board()
    session["board"] = board
    session.setdefault("nplays", 0)
    session.setdefault("highscore", 0)
    return render_template("board.html", board=board)


@app.get("/check-word")
def check_word():
    """AJAX: validate a word. Return JSON 'ok' | 'not-on-board' | 'not-a-word'."""
    word = (request.args.get("word") or "").lower().strip()
    board = session.get("board")

    # no board in session or blank guess → not-a-word
    if not word or not board:
        return jsonify(result="not-a-word")

    # 1) dictionary check
    if word not in WORDS:
        return jsonify(result="not-a-word")

    # 2) board check (helper provided by boggle.py)
    is_on_board = boggle_game.check_valid_word(board, word)
    if not is_on_board:
        return jsonify(result="not-on-board")

    # 3) passed both checks
    return jsonify(result="ok")
