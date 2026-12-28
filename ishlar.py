"""
Topshiriqlarni talabaga bog'lash.

Talaba /baholash/portfolio sahifasida ishlarini yuboradi. Ism va guruh ro'yxatdagi
talabaga mos kelsa, ish uning profiliga bog'lanadi. Mos kelmasa, o'qituvchi
/ishlar sahifasida talaba raqami bilan bog'laydi.

Yuborish doimiy baza (DATABASE_URL yoki DB_PATH) va ADMIN_PASSWORD Render'da kiritilgandagina
yoqiladi: aks holda ishlar server uxlaganda o'chib ketardi yoki begonalarga ochiq qolardi.
"""
import base64
import json
import re

from flask import Response, jsonify, redirect, render_template, request, session

from baholash import BARCHA, MEZONLAR, TEST
from baza import YUBORISH as YOQILGAN

XODIM = ("admin", "teacher")
FAYL_TURI = {"ish": "Talaba ishi", "sertifikat": "Sertifikat yoki yutuq"}
FAYL_MAX = 4 * 1024 * 1024


def jadvallar(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS ishlar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER, full_name TEXT NOT NULL, group_name TEXT NOT NULL,
        slug TEXT NOT NULL, data_json TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT (datetime('now', '+5 hours')))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS baholar (
        student_id INTEGER PRIMARY KEY, ballar_json TEXT NOT NULL, jami INTEGER NOT NULL,
        updated_at TIMESTAMP DEFAULT (datetime('now', '+5 hours')))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS fayllar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL, tur TEXT NOT NULL, nom TEXT NOT NULL, izoh TEXT,
        mime TEXT NOT NULL, data_b64 TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT (datetime('now', '+5 hours')))""")


def _mime(b):
    """Fayl turi nomiga emas, boshidagi belgilariga qarab aniqlanadi."""
    if b[:5] == b"%PDF-":
        return "application/pdf"
    if b[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    return None


def fayllar(conn, sid):
    return conn.execute("SELECT id, tur, nom, izoh, created_at FROM fayllar WHERE student_id=? ORDER BY id", (sid,)).fetchall()


def _ism(s):
    s = re.sub(r"[‘’ʻʼ`´']", "", str(s or "").lower())
    return frozenset(re.findall(r"[^\W\d_]+", s)[:2])


def _guruh(s):
    return re.sub(r"[\W_]", "", str(s or "").lower())


def talabani_top(conn, ism, guruh):
    """Familiya+ism va guruh yagona talabaga mos kelsa, uning id raqami."""
    n, g = _ism(ism), _guruh(guruh)
    if len(n) < 2 or not g:
        return None
    mos = [r["id"] for r in conn.execute("SELECT id, name, grade FROM students")
           if _guruh(r["grade"]) == g and _ism(r["name"]) == n]
    return mos[0] if len(mos) == 1 else None


def nomi(slug):
    return "Tarixiy-faktologik test" if slug == "test" else BARCHA[slug]["nom"]


def ish_sonlari(conn):
    soni = dict(conn.execute("SELECT student_id, COUNT(DISTINCT slug) FROM ishlar "
                             "WHERE student_id IS NOT NULL GROUP BY student_id").fetchall())
    for sid, n in conn.execute("SELECT student_id, COUNT(*) FROM fayllar WHERE tur='ish' GROUP BY student_id").fetchall():
        soni[sid] = soni.get(sid, 0) + n
    return soni


def talaba_ishlari(conn, sid):
    """Har bir topshiriqning oxirgi topshirilgan nusxasi."""
    natija = []
    for r in conn.execute("SELECT * FROM ishlar WHERE id IN (SELECT MAX(id) FROM ishlar "
                          "WHERE student_id=? GROUP BY slug) ORDER BY id", (sid,)):
        if r["slug"] == "test" or r["slug"] in BARCHA:
            natija.append(_ochish(r))
    return natija


def _ochish(r):
    d = json.loads(r["data_json"])
    if r["slug"] == "test":
        javob = [("Natija", f"{d['n']} / {d['jami']}")]
    else:
        javob = [(q, d[k]) for k, q, _ in BARCHA[r["slug"]]["fields"] if d.get(k)]
    return {"id": r["id"], "nom": nomi(r["slug"]), "sana": r["created_at"][:10], "javob": javob,
            "mezon": "Kognitiv" if r["slug"] == "test" else BARCHA[r["slug"]]["mezon"],
            "ism": r["full_name"], "guruh": r["group_name"]}


def baho(conn, sid):
    r = conn.execute("SELECT * FROM baholar WHERE student_id=?", (sid,)).fetchone()
    if r is None:
        return None
    j = r["jami"]
    return {"ballar": json.loads(r["ballar_json"]), "jami": j,
            "daraja": "yuqori" if j >= 13 else "o‘rta" if j >= 9 else "past"}


def register_ishlar(app, get_db, tozala):
    @app.route("/ishlar/api", methods=["POST"])
    def ishlar_yuborish():
        if not YOQILGAN:
            return jsonify(ok=False, error="Yuborish hali yoqilmagan"), 503
        if (request.content_length or 0) > 300_000:
            return jsonify(ok=False, error="Matn juda uzun"), 413
        d = request.get_json(silent=True)
        if not isinstance(d, dict) or not isinstance(d.get("ishlar"), dict):
            return jsonify(ok=False, error="Ma’lumot noto‘g‘ri"), 400
        ism, guruh = tozala(d.get("ism"))[:150], tozala(d.get("guruh"))[:60]
        if len(_ism(ism)) < 2 or not _guruh(guruh):
            return jsonify(ok=False, error="Familiya, ism va guruhni to‘liq yozing"), 400
        toza = []
        for slug, v in d["ishlar"].items():
            if not isinstance(v, dict):
                continue
            if slug == "test":
                n = v.get("n")
                if type(n) is int and 0 <= n <= len(TEST):
                    toza.append((slug, {"n": n, "jami": len(TEST)}))
            elif slug in BARCHA:
                j = {k: tozala(v.get(k))[:8000] for k, _, _ in BARCHA[slug]["fields"]}
                j = {k: x for k, x in j.items() if x}
                if j:
                    toza.append((slug, j))
        if not toza:
            return jsonify(ok=False, error="Yuboriladigan ish yo‘q"), 400
        conn = get_db()
        jadvallar(conn)
        sid = talabani_top(conn, ism, guruh)
        conn.executemany("INSERT INTO ishlar (student_id, full_name, group_name, slug, data_json) VALUES (?,?,?,?,?)",
                         [(sid, ism, guruh, s, json.dumps(j, ensure_ascii=False)) for s, j in toza])
        conn.commit()
        conn.close()
        return jsonify(ok=True, soni=len(toza))

    @app.route("/ishlar")
    def ishlar_royxati():
        if session.get("role") not in XODIM:
            return redirect("/login")
        conn = get_db()
        jadvallar(conn)
        ochiq = [_ochish(r) for r in conn.execute("SELECT * FROM ishlar WHERE student_id IS NULL ORDER BY id DESC")
                 if r["slug"] == "test" or r["slug"] in BARCHA]
        soni = ish_sonlari(conn)
        bor = [(s, soni[s["id"]], baho(conn, s["id"])) for s in
               conn.execute("SELECT * FROM students ORDER BY grade, name") if s["id"] in soni]
        conn.close()
        return render_template("ishlar.html", ochiq=ochiq, bor=bor, yoqilgan=YOQILGAN)

    @app.route("/ishlar/<int:ish_id>/bogla", methods=["POST"])
    def ish_boglash(ish_id):
        if session.get("role") not in XODIM:
            return redirect("/login")
        m = re.fullmatch(r"\s*(?:T-?)?0*(\d+)\s*", request.form.get("raqam", ""), re.I)
        conn = get_db()
        jadvallar(conn)
        if m and conn.execute("SELECT 1 FROM students WHERE id=?", (int(m[1]),)).fetchone():
            conn.execute("UPDATE ishlar SET student_id=? WHERE id=? AND student_id IS NULL", (int(m[1]), ish_id))
            conn.commit()
        conn.close()
        return redirect("/ishlar")

    @app.route("/student/<int:sid>/fayl", methods=["POST"])
    def fayl_yuklash(sid):
        if session.get("role") not in XODIM:
            return redirect("/login")
        if (request.content_length or 0) > FAYL_MAX + 100_000:
            return "Fayl 4 MB dan katta. Kichikroq nusxasini yuklang.", 413
        f, tur = request.files.get("fayl"), request.form.get("tur")
        nom, izoh = tozala(request.form.get("nom"))[:200], tozala(request.form.get("izoh"))[:1000]
        b = f.read(FAYL_MAX + 1) if f else b""
        mime = _mime(b)
        if len(b) > FAYL_MAX:
            return "Fayl 4 MB dan katta. Kichikroq nusxasini yuklang.", 413
        if not mime or tur not in FAYL_TURI or not nom:
            return "Nomini yozing va PDF, JPG yoki PNG fayl tanlang.", 400
        conn = get_db()
        jadvallar(conn)
        if conn.execute("SELECT 1 FROM students WHERE id=?", (sid,)).fetchone():
            conn.execute("INSERT INTO fayllar (student_id, tur, nom, izoh, mime, data_b64) VALUES (?,?,?,?,?,?)",
                         (sid, tur, nom, izoh, mime, base64.b64encode(b).decode()))
            conn.commit()
        conn.close()
        return redirect(f"/student/{sid}#fayllar")

    @app.route("/fayl/<int:fid>")
    def fayl_korish(fid):
        if session.get("role") not in XODIM:
            return redirect("/login")
        conn = get_db()
        jadvallar(conn)
        r = conn.execute("SELECT mime, data_b64 FROM fayllar WHERE id=?", (fid,)).fetchone()
        conn.close()
        if r is None:
            return "Fayl topilmadi", 404
        return Response(base64.b64decode(r["data_b64"]), mimetype=r["mime"],
                        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"})

    @app.route("/fayl/<int:fid>/ochir", methods=["POST"])
    def fayl_ochirish(fid):
        if session.get("role") not in XODIM:
            return redirect("/login")
        conn = get_db()
        jadvallar(conn)
        r = conn.execute("SELECT student_id FROM fayllar WHERE id=?", (fid,)).fetchone()
        conn.execute("DELETE FROM fayllar WHERE id=?", (fid,))
        conn.commit()
        conn.close()
        return redirect(f"/student/{r['student_id']}#fayllar" if r else "/ishlar")

    @app.route("/student/<int:sid>/baho", methods=["POST"])
    def talaba_bahosi(sid):
        if session.get("role") not in XODIM:
            return redirect("/login")
        b = {n: request.form.get(f"m{i}") for i, (n, _) in enumerate(MEZONLAR)}
        if any(v not in ("1", "2", "3") for v in b.values()):
            return "Beshta mezonning hammasiga ball qo‘ying.", 400
        b = {k: int(v) for k, v in b.items()}
        conn = get_db()
        jadvallar(conn)
        if conn.execute("SELECT 1 FROM students WHERE id=?", (sid,)).fetchone():
            conn.execute("INSERT INTO baholar (student_id, ballar_json, jami) VALUES (?,?,?) ON CONFLICT (student_id) "
                         "DO UPDATE SET ballar_json=excluded.ballar_json, jami=excluded.jami",
                         (sid, json.dumps(b, ensure_ascii=False), sum(b.values())))
            conn.commit()
        conn.close()
        return redirect(f"/student/{sid}")
