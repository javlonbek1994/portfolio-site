"""
Kahoot test natijalarini sayt bazasiga (database.db) saqlash.

Tartib:
  1. Kahoot'da: Reports -> o'yinni tanlang -> "Download report" (.xlsx).
  2. Saytda admin yoki o'qituvchi sifatida kirib, /kahoot sahifasida faylni yuklang.
  3. Natijalar kahoot_games va kahoot_results jadvallariga yoziladi.
"""
import csv
import io
from datetime import datetime

from flask import Response, redirect, render_template, request, session
from openpyxl import load_workbook

ALLOWED_ROLES = ("admin", "teacher")

COLUMN_KEYS = {
    "rank": ("rank", "место", "o'rin", "o‘rin"),
    "player": ("player", "nickname", "игрок", "ishtirokchi", "o'yinchi", "o‘yinchi"),
    "score": ("total score", "score", "баллы", "очки", "ball"),
    "correct": ("correct", "правильн", "to'g'ri", "to‘g‘ri"),
    "incorrect": ("incorrect", "неправильн", "noto'g'ri", "noto‘g‘ri"),
}


def _norm(value):
    return str(value).strip().lower() if value is not None else ""


def _to_int(value):
    try:
        return int(float(str(value).replace(",", "").replace(" ", "").strip()))
    except (TypeError, ValueError):
        return None


def _match_columns(header_row):
    cols = {}
    for idx, cell in enumerate(header_row):
        text = _norm(cell)
        if not text:
            continue
        for key in ("incorrect", "correct", "rank", "player", "score"):
            if key in cols:
                continue
            if any(k in text for k in COLUMN_KEYS[key]):
                if key == "correct" and any(k in text for k in COLUMN_KEYS["incorrect"]):
                    continue
                cols[key] = idx
                break
    return cols


def parse_kahoot_report(file_obj):
    """Kahoot .xlsx hisobotidan (test_nomi, natijalar_royxati) qaytaradi."""
    wb = load_workbook(file_obj, read_only=True, data_only=True)

    title = None
    overview = next((ws for ws in wb.worksheets if "overview" in ws.title.lower()), None)
    if overview is not None:
        for row in overview.iter_rows(values_only=True):
            first = next((c for c in row if c not in (None, "")), None)
            if first:
                title = str(first).strip()
                break

    sheets = sorted(wb.worksheets,
                    key=lambda ws: 0 if "final score" in ws.title.lower() else 1)
    for ws in sheets:
        rows = list(ws.iter_rows(values_only=True))
        for h_idx, row in enumerate(rows[:15]):
            cols = _match_columns(row)
            if "player" not in cols or not ("score" in cols or "correct" in cols):
                continue
            results = []
            for r in rows[h_idx + 1:]:
                def get(key):
                    i = cols.get(key)
                    return r[i] if i is not None and i < len(r) else None
                name = get("player")
                if name in (None, ""):
                    continue
                results.append({
                    "rank": _to_int(get("rank")),
                    "player": str(name).strip()[:200],
                    "score": _to_int(get("score")),
                    "correct": _to_int(get("correct")),
                    "incorrect": _to_int(get("incorrect")),
                })
            if results:
                if all(x["rank"] is None for x in results):
                    results.sort(key=lambda x: x["score"] or 0, reverse=True)
                    for i, x in enumerate(results, 1):
                        x["rank"] = i
                wb.close()
                return title, results
    wb.close()
    raise ValueError("faylda Kahoot natijalari jadvali topilmadi "
                     "(\"Final Scores\" varag'i yoki \"Player\" ustuni yo'q)")


def _ensure_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS kahoot_games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            group_name TEXT,
            played_on TEXT,
            filename TEXT,
            uploaded_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS kahoot_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER NOT NULL,
            student_id INTEGER,
            rank INTEGER,
            player TEXT NOT NULL,
            score INTEGER,
            correct INTEGER,
            incorrect INTEGER,
            FOREIGN KEY (game_id) REFERENCES kahoot_games(id)
        )
    """)
    conn.commit()


def register_kahoot(app, get_db):
    """app.py ichida: register_kahoot(app, get_db)"""

    def allowed():
        return session.get("role") in ALLOWED_ROLES

    @app.route("/kahoot", methods=["GET", "POST"])
    def kahoot_list():
        if not allowed():
            return redirect("/login")

        conn = get_db()
        _ensure_tables(conn)
        message, error = None, None

        if request.method == "POST":
            f = request.files.get("report")
            if not f or not f.filename.lower().endswith(".xlsx"):
                error = "Kahoot'dan yuklab olingan .xlsx faylni tanlang."
            else:
                try:
                    title, rows = parse_kahoot_report(io.BytesIO(f.read()))
                except Exception as exc:  # noqa: BLE001
                    error = f"Faylni o'qib bo'lmadi: {exc}"
                else:
                    game_title = (request.form.get("title") or "").strip() or title or f.filename
                    played_on = request.form.get("played_on") or datetime.now().strftime("%Y-%m-%d")
                    cur = conn.execute("""
                        INSERT INTO kahoot_games
                        (title, group_name, played_on, filename, uploaded_by)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        game_title[:300],
                        (request.form.get("group_name") or "").strip()[:200],
                        played_on,
                        f.filename[:300],
                        session.get("full_name") or session.get("username"),
                    ))
                    game_id = cur.lastrowid

                    # Ishtirokchini saytdagi talaba bilan ism bo'yicha bog'lash
                    students = {
                        _norm(s["name"]): s["id"]
                        for s in conn.execute("SELECT id, name FROM students").fetchall()
                    }
                    for r in rows:
                        conn.execute("""
                            INSERT INTO kahoot_results
                            (game_id, student_id, rank, player, score, correct, incorrect)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (game_id, students.get(_norm(r["player"])), r["rank"],
                              r["player"], r["score"], r["correct"], r["incorrect"]))
                    conn.commit()
                    conn.close()
                    return redirect(f"/kahoot/{game_id}")

        games = conn.execute("""
            SELECT g.*, COUNT(r.id) AS players, ROUND(AVG(r.score)) AS avg_score
            FROM kahoot_games g
            LEFT JOIN kahoot_results r ON r.game_id = g.id
            GROUP BY g.id
            ORDER BY g.id DESC
        """).fetchall()
        conn.close()
        return render_template("kahoot.html", games=games, game=None,
                               results=None, message=message, error=error)

    @app.route("/kahoot/<int:game_id>")
    def kahoot_detail(game_id):
        if not allowed():
            return redirect("/login")
        conn = get_db()
        _ensure_tables(conn)
        game = conn.execute("SELECT * FROM kahoot_games WHERE id = ?", (game_id,)).fetchone()
        if game is None:
            conn.close()
            return "Test topilmadi", 404
        results = conn.execute("""
            SELECT * FROM kahoot_results WHERE game_id = ? ORDER BY rank, id
        """, (game_id,)).fetchall()
        conn.close()
        return render_template("kahoot.html", games=None, game=game,
                               results=results, message=None, error=None)

    @app.route("/kahoot/<int:game_id>/csv")
    def kahoot_csv(game_id):
        if not allowed():
            return redirect("/login")
        conn = get_db()
        _ensure_tables(conn)
        results = conn.execute("""
            SELECT * FROM kahoot_results WHERE game_id = ? ORDER BY rank, id
        """, (game_id,)).fetchall()
        conn.close()
        out = io.StringIO()
        w = csv.writer(out)
        w.writerow(["O'rin", "Ishtirokchi", "Ball", "To'g'ri", "Noto'g'ri"])
        for r in results:
            w.writerow([r["rank"], r["player"], r["score"], r["correct"], r["incorrect"]])
        return Response("﻿" + out.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition":
                                 f"attachment; filename=kahoot_{game_id}.csv"})

    @app.route("/kahoot/<int:game_id>/delete", methods=["POST"])
    def kahoot_delete(game_id):
        if not allowed():
            return redirect("/login")
        conn = get_db()
        _ensure_tables(conn)
        conn.execute("DELETE FROM kahoot_results WHERE game_id = ?", (game_id,))
        conn.execute("DELETE FROM kahoot_games WHERE id = ?", (game_id,))
        conn.commit()
        conn.close()
        return redirect("/kahoot")
