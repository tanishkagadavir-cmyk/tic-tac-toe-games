import random

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]


def winner(board):
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def minimax(board, turn, ai, human, depth):
    """Return the score of the position for the AI (higher is better)."""
    w = winner(board)
    if w == ai:
        return 10 - depth
    if w == human:
        return depth - 10
    if "" not in board:
        return 0

    scores = []
    for i in range(9):
        if board[i] == "":
            board[i] = turn
            next_turn = human if turn == ai else ai
            scores.append(minimax(board, next_turn, ai, human, depth + 1))
            board[i] = ""
    return max(scores) if turn == ai else min(scores)


def best_moves(board, ai):
    """Return every move that has the best minimax score."""
    human = "O" if ai == "X" else "X"
    results = []
    for i in range(9):
        if board[i] == "":
            board[i] = ai
            score = minimax(board, human, ai, human, 1)
            board[i] = ""
            results.append((score, i))
    top = max(s for s, _ in results)
    return [i for s, i in results if s == top]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ai-move", methods=["POST"])
def ai_move():
    data = request.get_json(silent=True) or {}
    board = data.get("board")
    ai = data.get("ai", "O")
    difficulty = data.get("difficulty", "medium")

    valid_board = (
        isinstance(board, list)
        and len(board) == 9
        and all(cell in ("", "X", "O") for cell in board)
    )
    if not valid_board or ai not in ("X", "O") or difficulty not in ("easy", "medium", "hard"):
        return jsonify(error="Invalid request"), 400

    free = [i for i, cell in enumerate(board) if cell == ""]
    if not free or winner(board):
        return jsonify(error="Game is already over"), 400

    # easy = random, medium = smart half the time, hard = unbeatable
    smart_chance = {"easy": 0.0, "medium": 0.5, "hard": 1.0}[difficulty]
    if random.random() < smart_chance:
        move = random.choice(best_moves(board, ai))
    else:
        move = random.choice(free)

    return jsonify(move=move)


if __name__ == "__main__":
    app.run(debug=True)