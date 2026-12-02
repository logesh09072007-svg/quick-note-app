import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_NAME = "notes.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/notes", methods=["GET"])
def get_notes():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
        return jsonify([dict(row) for row in rows])

@app.route("/api/notes", methods=["POST"])
def add_note():
    data = request.get_json()
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"error": "Note cannot be empty"}), 400

    timestamp = datetime.now().strftime("%b %d, %I:%M %p")
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute(
            "INSERT INTO notes (content, created_at) VALUES (?, ?)",
            (content, timestamp),
        )
        note_id = cursor.lastrowid

    return jsonify({"id": note_id, "content": content, "created_at": timestamp}), 201

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
