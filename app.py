from flask import Flask, render_template, request, redirect, session
import os
import re
import secrets
import pandas as pd

from eksponatlar import register_eksponatlar
from namuna import register_namuna
from baholash import MEZONLAR
from baza import DOIMIY, PG_URL, get_db, yopish
from ishlar import FAYL_TURI, baho, fayllar, ish_sonlari, jadvallar, register_ishlar, talaba_ishlari

app = Flask(__name__)

# Render'da: DATABASE_URL=<Neon manzili> (yoki DB_PATH), ADMIN_PASSWORD=<yangi parol>
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
app.teardown_appcontext(yopish)


def maxfiy_kalit():
    """Sessiya kaliti kodda emas, bazaning o'zida saqlanadi."""
    if not DOIMIY:
        return os.environ.get("SECRET_KEY") or "muzeylab_secret_key"
    conn = get_db()
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS sozlama (nom TEXT PRIMARY KEY, qiymat TEXT NOT NULL)")
        conn.execute("INSERT INTO sozlama (nom, qiymat) VALUES ('kalit', ?) ON CONFLICT (nom) DO NOTHING",
                     (secrets.token_hex(32),))
        conn.commit()
        return conn.execute("SELECT qiymat FROM sozlama WHERE nom='kalit'").fetchone()[0]
    finally:
        conn.close()


app.secret_key = maxfiy_kalit()
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Pasport (AB1234567) va JSHSHIR (14 raqam) hech qachon saqlanmaydi va ko'rsatilmaydi
SHAXSIY = re.compile(r"\b[A-Z]{2}\s?-?\d{7}\b|\b\d{14}\b", re.I)


def tozala(matn):
    return SHAXSIY.sub("", str(matn or "")).strip()


def shaxsiyni_ochir(conn):
    ustunlar = ("name", "grade", "direction", "description")
    for r in conn.execute("SELECT id, name, grade, direction, description FROM students").fetchall():
        if any(SHAXSIY.search(str(r[u] or "")) for u in ustunlar):
            conn.execute("UPDATE students SET name=?, grade=?, direction=?, description=? WHERE id=?",
                         [tozala(r[u]) for u in ustunlar] + [r["id"]])
    for r in conn.execute("SELECT id, full_name FROM users").fetchall():
        if SHAXSIY.search(str(r["full_name"] or "")):
            conn.execute("UPDATE users SET full_name=? WHERE id=?", (tozala(r["full_name"]), r["id"]))
    conn.commit()


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            grade TEXT NOT NULL,
            direction TEXT NOT NULL,
            works INTEGER DEFAULT 0,
            score INTEGER DEFAULT 80,
            image TEXT,
            description TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reflections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            reflection_type TEXT NOT NULL,
            text TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS diagnostic_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            total_score INTEGER,
            percent INTEGER,
            level TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    user_count = conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    if user_count == 0:
        conn.execute("""
            INSERT INTO users
            (username, password, role, full_name)
            VALUES (?, ?, ?, ?)
        """, ("admin", "12345", "admin", "Administrator"))

        conn.execute("""
            INSERT INTO users
            (username, password, role, full_name)
            VALUES (?, ?, ?, ?)
        """, ("teacher", "12345", "teacher", "O‘qituvchi"))

        conn.execute("""
            INSERT INTO users
            (username, password, role, full_name)
            VALUES (?, ?, ?, ?)
        """, ("student", "12345", "student", "Talaba"))

        conn.commit()

    # Doimiy bazada kodda ochiq turgan 12345 paroli hech qachon ishlamaydi
    parol = ADMIN_PASSWORD or (secrets.token_urlsafe(24) if DOIMIY else None)
    if parol:
        conn.execute("UPDATE users SET password=? WHERE role IN ('admin', 'teacher') AND password<>?",
                     (parol, parol))
        conn.commit()

    jadvallar(conn)

    count = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    if count == 0 and not PG_URL:
        conn.execute("""
            INSERT INTO students
            (name, grade, direction, works, score, image, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            "Aliyev Muhammad",
            "Namuna",
            "Pedagogik portfel",
            0,
            0,
            "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=900&q=80",
            "Tarixiy tafakkur va muzey pedagogikasi bo‘yicha faol talaba."
        ))

        conn.execute("""
            INSERT INTO students
            (name, grade, direction, works, score, image, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            "Karimova Madina",
            "Namuna",
            "Akademik yutuqlar",
            0,
            0,
            "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=900&q=80",
            "Madaniy meros va tarixiy manbalar bilan ishlash bo‘yicha portfolio yuritadi."
        ))

        conn.commit()

    conn.close()


YANGI_SAYT = "https://muzey-lab.onrender.com"


@app.before_request
def yangi_saytga():
    """muzey-lab.uz hali eski serverga ulangan. U yerda doimiy baza yo'q,
    shuning uchun tashrif yangi saytga o'tkaziladi. Domen yangi serverga
    ulangach (DATABASE_URL bor joyda) bu qoida o'zi ishlamay qoladi."""
    if not DOIMIY and request.host.split(":")[0].lower() in ("muzey-lab.uz", "www.muzey-lab.uz"):
        return redirect(YANGI_SAYT + request.full_path.rstrip("?"), code=307)


tayyor = False


@app.before_request
def before_request():
    global tayyor
    if request.endpoint == "static" or (PG_URL and tayyor):
        return
    init_db()
    conn = get_db()
    shaxsiyni_ochir(conn)
    conn.close()
    tayyor = True


@app.context_processor
def ism_yordamchi():
    def ism(s):
        """Ochiq sahifada ism o'rniga kod chiqadi."""
        if session.get("role") in ("admin", "teacher"):
            return s["name"]
        return f"Talaba T-{s['id']:03d}"
    return dict(ism=ism)


@app.route("/")
def home():
    return render_template("index.html")


def xodim_mi():
    """Talabalar ro'yxatini admin va o'qituvchi ko'radi, ochiq saytda chiqmaydi."""
    return session.get("role") in ("admin", "teacher")


@app.route("/portfolio")
def portfolio():
    if not xodim_mi():
        return render_template("portfolio.html", students=[], soni={}, yopiq=True)
    conn = get_db()
    students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    soni = ish_sonlari(conn)
    conn.close()
    students = sorted(students, key=lambda s: -soni.get(s["id"], 0))  # ish topshirganlar oldinda
    return render_template("portfolio.html", students=students, soni=soni)


@app.route("/student")
def student_list():
    if not xodim_mi():
        return render_template("student_list.html", students=[], yopiq=True)
    conn = get_db()
    students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    soni = ish_sonlari(conn)
    conn.close()
    students = sorted(students, key=lambda s: -soni.get(s["id"], 0))

    return render_template("student_list.html", students=students, soni=soni)


@app.route("/student/<int:student_id>")
def student_detail(student_id):
    if not xodim_mi():
        return redirect("/student")
    conn = get_db()
    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Talaba topilmadi", 404

    ishlar, b = talaba_ishlari(conn, student_id), baho(conn, student_id)
    fayl = fayllar(conn, student_id)
    conn.close()
    return render_template("student.html", student=student, ishlar=ishlar, baho=b, fayl=fayl, fayl_turi=FAYL_TURI, mezonlar=MEZONLAR,
                           xodim=session.get("role") in ("admin", "teacher"))


@app.route("/student-dashboard")
def student_dashboard():
    if session.get("role") != "student":
        return redirect("/login")

    return render_template("student_dashboard.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/museum")
def museum():
    return render_template("museum.html")


@app.route("/achievements")
def achievements():
    return render_template("achievements.html")


@app.route("/reflection", methods=["GET", "POST"])
def reflection():
    score = None

    if request.method == "POST":
        student_name = request.form.get("student_name")
        reflection_type = request.form.get("reflection_type")
        text = request.form.get("text", "")

        reflection_score = 0
        text_lower = text.lower()

        if len(text) >= 300:
            reflection_score += 5

        if "tajriba" in text_lower or "xulosa" in text_lower:
            reflection_score += 5

        if "muammo" in text_lower or "yechim" in text_lower:
            reflection_score += 5

        if "reja" in text_lower or "rivojlanish" in text_lower:
            reflection_score += 5

        conn = get_db()

        conn.execute("""
            INSERT INTO reflections
            (student_name, reflection_type, text, score)
            VALUES (?, ?, ?, ?)
        """, (
            student_name,
            reflection_type,
            text,
            reflection_score
        ))

        conn.commit()
        conn.close()

        score = reflection_score

    return render_template("reflection.html", score=score)


@app.route("/diagnostic")
def diagnostic():
    return render_template("diagnostic.html")


@app.route("/diagnostic/source")
def diagnostic_source():
    return redirect("/baholash/besh-savol")


@app.route("/diagnostic/thinking")
def diagnostic_thinking():
    return redirect("/baholash/sabab-oqibat")


@app.route("/diagnostic/reflection")
def diagnostic_reflection():
    return redirect("/baholash/kundalik")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["full_name"] = user["full_name"]

            if user["role"] == "admin":
                return redirect("/admin")

            if user["role"] == "teacher":
                return redirect("/teacher")

            return redirect("/student-dashboard")

        error = "Login yoki parol noto‘g‘ri"

    return render_template("login.html", error=error)


@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return redirect("/login")

    conn = get_db()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_works = conn.execute(
        "SELECT COALESCE(SUM(works), 0) FROM students"
    ).fetchone()[0]

    avg = conn.execute(
        "SELECT COALESCE(ROUND(AVG(score)), 0) FROM students"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        students=students,
        total_students=total_students,
        total_works=total_works,
        active=total_students,
        avg=avg
    )


@app.route("/teacher")
def teacher():
    if session.get("role") != "teacher":
        return redirect("/login")

    conn = get_db()
    students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    conn.close()

    return render_template("teacher.html", students=students)

@app.route("/admin/import", methods=["POST"])
def admin_import():
    if session.get("role") != "admin":
        return redirect("/login")

    file = request.files.get("excel_file")

    if not file:
        return redirect("/admin")

    df = pd.read_excel(file, dtype=str).fillna("")

    def ustun(*belgilar):
        for u in df.columns:
            nom = re.sub(r"[^a-z]", "", str(u).lower())
            if any(b in nom for b in belgilar):
                return u
        return None

    # Faqat F.I.Sh., guruh va yo'nalish olinadi. Pasport, ID, telefon va
    # boshqa ustunlar o'qilmaydi. Ball qo'yilmaydi (0 = baholanmagan).
    ism = ustun("fish", "fio", "ismi", "familiya")
    guruh = ustun("akademikguruh") or ustun("guruh")
    yonalish = ustun("yonalish", "yunalish")

    if ism is None or guruh is None:
        return "Faylda F.I.Sh. va guruh ustunlari topilmadi. Sarlavhalar birinchi qatorda bo'lsin.", 400

    conn = get_db()
    bor = {(r["name"], r["grade"]) for r in conn.execute("SELECT name, grade FROM students")}

    yangi = []
    for _, row in df.iterrows():
        nom, gr = tozala(row[ism]), tozala(row[guruh])
        if not nom or (nom, gr) in bor:
            continue
        bor.add((nom, gr))
        yangi.append((nom, gr, tozala(row[yonalish]) if yonalish is not None else ""))

    conn.executemany("""
        INSERT INTO students
        (name, grade, direction, works, score, image, description)
        VALUES (?, ?, ?, 0, 0, '', '')
    """, yangi)

    conn.commit()
    conn.close()

    return redirect("/admin")


@app.route("/admin/add", methods=["POST"])
def admin_add():
    if session.get("role") != "admin":
        return redirect("/login")

    name = request.form.get("name")
    grade = request.form.get("grade")
    direction = request.form.get("direction")
    works = request.form.get("works", 0)

    historical = int(request.form.get("historical", 0))
    museum = int(request.form.get("museum", 0))
    reflection = int(request.form.get("reflection", 0))
    portfolio = int(request.form.get("portfolio", 0))

    score = historical + museum + reflection + portfolio

    image = request.form.get("image")
    description = request.form.get("description")

    if not image:
        image = "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=900&q=80"

    if not description:
        description = "Talabaning pedagogik portfeli va o‘quv faoliyati haqida ma’lumot."

    conn = get_db()

    conn.execute("""
        INSERT INTO students
        (name, grade, direction, works, score, image, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        tozala(name),
        tozala(grade),
        tozala(direction),
        int(works),
        int(score),
        image,
        tozala(description)
    ))

    conn.commit()
    conn.close()

    return redirect("/admin")


@app.route("/admin/delete/<int:student_id>", methods=["POST"])
def admin_delete(student_id):
    if session.get("role") != "admin":
        return redirect("/login")

    conn = get_db()

    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )
    # id qayta ishlatilsa, eski ishlar yangi talabaga o'tib ketmasin
    conn.execute("UPDATE ishlar SET student_id = NULL WHERE student_id = ?", (student_id,))
    conn.execute("DELETE FROM baholar WHERE student_id = ?", (student_id,))
    conn.execute("DELETE FROM fayllar WHERE student_id = ?", (student_id,))

    conn.commit()
    conn.close()

    return redirect("/admin")


@app.route("/admin/delete-all", methods=["POST"])
def admin_delete_all():
    if session.get("role") != "admin":
        return redirect("/login")

    soz = re.sub(r"[^a-z]", "", request.form.get("tasdiq", "").lower())
    if soz != "ochirish":
        return "Tasdiqlash so‘zi noto‘g‘ri. Hech narsa o‘chirilmadi.", 400

    conn = get_db()
    # Topshirilgan ishlar qoladi, faqat talabadan uziladi
    conn.execute("UPDATE ishlar SET student_id = NULL WHERE student_id IS NOT NULL")
    conn.execute("DELETE FROM baholar")
    conn.execute("DELETE FROM fayllar")
    conn.execute("DELETE FROM students")
    conn.commit()
    conn.close()

    return redirect("/admin")


from kahoot import register_kahoot
register_kahoot(app, get_db)

from quiz import register_quiz
register_quiz(app, get_db)

from baholash import register_baholash
register_baholash(app)
register_eksponatlar(app)
register_namuna(app)

register_ishlar(app, get_db, tozala)


@app.route("/logout")
@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )
