from __future__ import annotations

import os
import random
import sqlite3
from datetime import datetime
from typing import Any

from flask import Flask, redirect, render_template, request, session, url_for, flash, g

from questions import QUESTIONS


def create_app() -> Flask:
    app = Flask(__name__)
    # Change this in production
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")
    app.config["DATABASE"] = os.path.join(os.path.dirname(__file__), "leaderboard.sqlite3")

    def get_db() -> sqlite3.Connection:
        if "db" not in g:
            conn = sqlite3.connect(app.config["DATABASE"])
            conn.row_factory = sqlite3.Row
            g.db = conn
        return g.db  # type: ignore[return-value]

    @app.teardown_appcontext
    def close_db(exc: Exception | None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db() -> None:
        db = get_db()
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                correct INTEGER NOT NULL,
                total INTEGER NOT NULL,
                played_at TEXT NOT NULL
            )
            """
        )
        db.commit()

    @app.before_request
    def _ensure_db() -> None:
        init_db()

    def start_new_game(player_name: str) -> None:
        q_ids = list(range(len(QUESTIONS)))
        random.shuffle(q_ids)  # questions can be mixed
        session.clear()
        session["player_name"] = player_name.strip()
        session["q_ids"] = q_ids
        session["idx"] = 0
        session["correct"] = 0
        session["total"] = len(q_ids)

    def current_question() -> dict[str, Any] | None:
        idx = int(session.get("idx", 0))
        q_ids = session.get("q_ids", [])
        if not isinstance(q_ids, list) or idx >= len(q_ids):
            return None
        return QUESTIONS[int(q_ids[idx])]

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.post("/start")
    def start():
        name = (request.form.get("player_name") or "").strip()
        if not name:
            flash("Lütfen oyuncu adını yazın.")
            return redirect(url_for("home"))
        start_new_game(name)
        return redirect(url_for("ready"))

    @app.get("/ready")
    def ready():
        if "player_name" not in session:
            return redirect(url_for("home"))
        return render_template("ready.html", player_name=session.get("player_name"))

    @app.post("/begin")
    def begin():
        if "player_name" not in session:
            return redirect(url_for("home"))
        return redirect(url_for("quiz"))

    @app.get("/quiz")
    def quiz():
        if "player_name" not in session:
            return redirect(url_for("home"))

        q = current_question()
        if q is None:
            return redirect(url_for("result"))

        return render_template(
            "quiz.html",
            player_name=session.get("player_name"),
            question=q["question"],
            options=q["options"],
        )

    @app.post("/answer")
    def answer():
        if "player_name" not in session:
            return redirect(url_for("home"))

        q = current_question()
        if q is None:
            return redirect(url_for("result"))

        chosen = request.form.get("choice")
        correct = q["answer"]

        if chosen == correct:
            session["correct"] = int(session.get("correct", 0)) + 1
            flash("Doğru ✅")
        else:
            flash(f"Yanlış ❌ (Doğru: {correct})")

        session["idx"] = int(session.get("idx", 0)) + 1
        return redirect(url_for("quiz"))

    @app.get("/result")
    def result():
        if "player_name" not in session:
            return redirect(url_for("home"))
        return render_template(
            "result.html",
            player_name=session.get("player_name"),
            correct=int(session.get("correct", 0)),
            total=int(session.get("total", 0)),
        )

    @app.post("/save")
    def save():
        if "player_name" not in session:
            return redirect(url_for("home"))

        db = get_db()
        db.execute(
            "INSERT INTO leaderboard (player_name, correct, total, played_at) VALUES (?, ?, ?, ?)",
            (
                str(session.get("player_name")),
                int(session.get("correct", 0)),
                int(session.get("total", 0)),
                datetime.now().strftime("%d.%m.%Y %H:%M"),
            ),
        )
        db.commit()
        # after saving, clear session so next person can start fresh
        session.clear()
        return redirect(url_for("leaderboard"))

    @app.get("/leaderboard")
    def leaderboard():
        db = get_db()
        rows = db.execute(
            "SELECT player_name, correct, total, played_at FROM leaderboard ORDER BY correct DESC, played_at ASC LIMIT 50"
        ).fetchall()
        return render_template("leaderboard.html", rows=rows)

    @app.post("/reset")
    def reset():
        # Simple reset button for the teacher/admin
        token = (request.form.get("reset_token") or "").strip()
        # Default token is "reset" (you can change it via env var)
        if token != os.environ.get("LEADERBOARD_RESET_TOKEN", "reset"):
            flash("Sıfırlama anahtarı yanlış.")
            return redirect(url_for("leaderboard"))
        db = get_db()
        db.execute("DELETE FROM leaderboard")
        db.commit()
        flash("Puan tablosu sıfırlandı.")
        return redirect(url_for("leaderboard"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
