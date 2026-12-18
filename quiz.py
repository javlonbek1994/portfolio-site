"""
Onlayn test (Dinshunoslik) va uning natijalari.

  /test                 - talabalar uchun test sahifasi (akkaunt kerak emas)
  /test/api/result      - test tugaganda natija shu yerga yuboriladi (POST, JSON)
  /test/natijalar       - natijalar jadvali (faqat admin va o'qituvchi)
  /test/natijalar/csv   - natijalarni Excel uchun CSV faylga yuklab olish
"""
import csv
import io
import json
import os

from flask import Response, jsonify, redirect, render_template, request, send_from_directory, session

ALLOWED_ROLES = ("admin", "teacher")
QUIZ_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "test")


def _ensure_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz TEXT NOT NULL,
            full_name TEXT NOT NULL,
            group_name TEXT,
            correct INTEGER NOT NULL,
            total INTEGER NOT NULL,
            percent INTEGER NOT NULL,
            mode TEXT,
            wrong_json TEXT,
            created_at TIMESTAMP DEFAULT (datetime('now', '+5 hours'))
        )
    """)
    conn.commit()


def _int(value, lo, hi):
    try:
        v = int(value)
    except (TypeError, ValueError):
        return None
    return v if lo <= v <= hi else None


def register_quiz(app, get_db):
    """app.py ichida: register_quiz(app, get_db)"""

    def allowed():
        return session.get("role") in ALLOWED_ROLES

    @app.route("/test")
    def quiz_page():
        resp = send_from_directory(QUIZ_DIR, "dinshunoslik.html")
        resp.headers["Cache-Control"] = "no-cache"
        return resp

    @app.route("/test/api/result", methods=["POST"])
    def quiz_save_result():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name") or "").strip()[:150]
        group = str(data.get("group") or "").strip()[:100]
        total = _int(data.get("total"), 1, 500)
        correct = _int(data.get("correct"), 0, 500)
        if not name or total is None or correct is None or correct > total:
            return jsonify(ok=False, error="Ma'lumot noto'g'ri"), 400
        wrong = data.get("wrong") if isinstance(data.get("wrong"), list) else []
        wrong = [
            {k: str(w.get(k, ""))[:500] for k in ("q", "y", "c")}
            for w in wrong[:500] if isinstance(w, dict)
        ]
        mode = "xatolar" if data.get("mode") == "xatolar" else "to'liq"
        conn = get_db()
        _ensure_tables(conn)
        conn.execute("""
            INSERT INTO quiz_results
            (quiz, full_name, group_name, correct, total, percent, mode, wrong_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, ("dinshunoslik", name, group, correct, total,
              round(correct * 100 / total), mode, json.dumps(wrong, ensure_ascii=False)))
        conn.commit()
        conn.close()
        return jsonify(ok=True)

    def _rows(group):
        conn = get_db()
        _ensure_tables(conn)
        sql = "SELECT * FROM quiz_results"
        args = ()
        if group:
            sql += " WHERE group_name = ?"
            args = (group,)
        rows = conn.execute(sql + " ORDER BY id DESC", args).fetchall()
        groups = [r[0] for r in conn.execute(
            "SELECT DISTINCT group_name FROM quiz_results WHERE group_name <> '' ORDER BY group_name"
        ).fetchall()]
        conn.close()
        return rows, groups

    @app.route("/test/natijalar")
    def quiz_results():
        if not allowed():
            return redirect("/login")
        group = (request.args.get("guruh") or "").strip()
        rows, groups = _rows(group)
        avg = round(sum(r["percent"] for r in rows) / len(rows)) if rows else 0
        return render_template("quiz_results.html", rows=rows, groups=groups,
                               group=group, avg=avg)

    @app.route("/test/natijalar/<int:result_id>")
    def quiz_result_detail(result_id):
        if not allowed():
            return redirect("/login")
        conn = get_db()
        _ensure_tables(conn)
        row = conn.execute("SELECT * FROM quiz_results WHERE id = ?", (result_id,)).fetchone()
        conn.close()
        if row is None:
            return "Natija topilmadi", 404
        wrong = json.loads(row["wrong_json"] or "[]")
        return render_template("quiz_results.html", row=row, wrong=wrong)

    @app.route("/test/natijalar/csv")
    def quiz_results_csv():
        if not allowed():
            return redirect("/login")
        group = (request.args.get("guruh") or "").strip()
        rows, _ = _rows(group)
        out = io.StringIO()
        w = csv.writer(out, delimiter=";")
        w.writerow(["№", "Familiya va ism", "Guruh", "To'g'ri", "Jami", "Foiz", "Turi", "Sana"])
        for i, r in enumerate(rows, 1):
            w.writerow([i, r["full_name"], r["group_name"], r["correct"], r["total"],
                        r["percent"], r["mode"], r["created_at"]])
        return Response("\ufeff" + out.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition":
                                 "attachment; filename=test_natijalari.csv"})

    @app.route("/test/natijalar/<int:result_id>/delete", methods=["POST"])
    def quiz_result_delete(result_id):
        if not allowed():
            return redirect("/login")
        conn = get_db()
        _ensure_tables(conn)
        conn.execute("DELETE FROM quiz_results WHERE id = ?", (result_id,))
        conn.commit()
        conn.close()
        return redirect("/test/natijalar")
