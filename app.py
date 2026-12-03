import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)

if os.environ.get("VERCEL"):
    DB_NAME = "/tmp/portfolio.db"
else:
    DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio.db")

ADMIN_USER = "sira"
ADMIN_PASS = "uts2026"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            full_name TEXT NOT NULL,
            nickname TEXT NOT NULL,
            role TEXT NOT NULL,
            tagline TEXT NOT NULL,
            bio TEXT NOT NULL,
            location TEXT NOT NULL,
            email TEXT NOT NULL,
            github TEXT NOT NULL,
            photo_url TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            level INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            tech_stack TEXT NOT NULL,
            repo_url TEXT,
            demo_url TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS education (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            institution TEXT NOT NULL,
            major TEXT NOT NULL,
            period TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)

    # Seed Profile jika kosong
    cur.execute("SELECT COUNT(*) FROM profile")
    if cur.fetchone()[0] == 0:
        cur.execute("""
            INSERT INTO profile (id, full_name, nickname, role, tagline, bio, location, email, github, photo_url)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Sitti Rahma Sabania",
            "Sira",
            "Informatics Student & Web Developer",
            "We don't have to be great to start, but we have to start to be great.",
            "Informatics student at UNU Yogyakarta who focuses on building modern and responsive web interfaces, Python Flask backend applications, database design, and computer networks..",
            "Sleman, Yogyakarta, Indonesia",
            "strahmasabania@gmail.com",
            "https://github.com/sittirahmasabania",
            "/static/foto-sira.jpeg",
        ))

    # Seed Skills jika kosong
    cur.execute("SELECT COUNT(*) FROM skills")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO skills (name, category, level) VALUES (?, ?, ?)",
            [
                ("Python (Flask & FastAPI)", "Backend", 90),
                ("HTML5, CSS3 & Bootstrap", "Frontend", 92),
                ("JavaScript & React", "Frontend", 85),
                ("SQLite, MySQL & MongoDB", "Database", 86),
                ("Git & GitHub Workflow", "Tools", 88),
            ]
        )

    # Seed Projects jika kosong
    cur.execute("SELECT COUNT(*) FROM projects")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO projects (title, category, description, tech_stack, repo_url, demo_url) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    "SpitSpot Coffee Web",
                    "Web Design",
                    "Website profil kedai kopi responsif dengan katalog menu interaktif dan tata letak modern.",
                    "HTML, CSS, Bootstrap 5, JS",
                    "https://github.com/username-kamu/spitspot-coffee",
                    "#"
                ),
                (
                    "Kantin Kampus REST API",
                    "Backend & API",
                    "Sistem pengelolaan menu dan pesanan kantin kampus dilengkapi operasi CRUD dan integrasi cuaca real-time.",
                    "Python, Flask, REST API",
                    "https://github.com/username-kamu/kantin-kampus-api",
                    "#"
                ),
                (
                    "Dynamic CV & Portfolio Engine",
                    "Full-Stack Web",
                    "Aplikasi portofolio dinamis dengan halaman publik modern dan dashboard admin terproteksi.",
                    "Python, Flask, SQLite, Tailwind",
                    "https://github.com/username-kamu/dynamic-portfolio",
                    "#"
                ),
            ]
        )

    # Seed Education jika kosong
    cur.execute("SELECT COUNT(*) FROM education")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO education (institution, major, period, description) VALUES (?, ?, ?, ?)",
            [
                (
                    "Universitas Nahdlatul Ulama (UNU) Yogyakarta",
                    "S1 Informatika",
                    "2025 – Sekarang",
                    "Fokus pada Pemrograman Web, Basis Data, Struktur Data, Jaringan Komputer, dan Kecerdasan Buatan."
                ),
            ]
        )

    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Silakan login terlebih dahulu untuk mengakses dashboard.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ================= PUBLIC ROUTES =================
@app.route("/")
def index():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    skills = conn.execute("SELECT * FROM skills ORDER BY level DESC").fetchall()
    projects = conn.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    education = conn.execute("SELECT * FROM education ORDER BY id DESC").fetchall()
    conn.close()
    return render_template(
        "index.html",
        profile=profile,
        skills=skills,
        projects=projects,
        education=education
    )


# ================= AUTH ROUTES =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username == ADMIN_USER and password == ADMIN_PASS:
            session["logged_in"] = True
            flash("Login berhasil! Selamat datang di Dashboard.", "success")
            return redirect(url_for("dashboard"))
        flash("Username atau password salah!", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah keluar dari sesi pengelola.", "success")
    return redirect(url_for("index"))


# ================= DASHBOARD & CRUD ROUTES =================
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    profile = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    skills = conn.execute("SELECT * FROM skills ORDER BY id DESC").fetchall()
    projects = conn.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    education = conn.execute("SELECT * FROM education ORDER BY id DESC").fetchall()
    conn.close()
    return render_template(
        "dashboard.html",
        profile=profile,
        skills=skills,
        projects=projects,
        education=education
    )


@app.route("/profile/update", methods=["POST"])
@login_required
def update_profile():
    full_name = request.form.get("full_name", "").strip()
    nickname = request.form.get("nickname", "").strip()
    role = request.form.get("role", "").strip()
    tagline = request.form.get("tagline", "").strip()
    bio = request.form.get("bio", "").strip()
    location = request.form.get("location", "").strip()
    email = request.form.get("email", "").strip()
    github = request.form.get("github", "").strip()
    photo_url = request.form.get("photo_url", "").strip()

    if not all([full_name, nickname, role, tagline, bio, location, email, github, photo_url]):
        flash("Semua field profil wajib diisi!", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("""
        UPDATE profile
        SET full_name=?, nickname=?, role=?, tagline=?, bio=?, location=?, email=?, github=?, photo_url=?
        WHERE id=1
    """, (full_name, nickname, role, tagline, bio, location, email, github, photo_url))
    conn.commit()
    conn.close()
    flash("Profil utama berhasil diperbarui!", "success")
    return redirect(url_for("dashboard"))


# --- CRUD SKILLS ---
@app.route("/skills/add", methods=["POST"])
@login_required
def add_skill():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    level_raw = request.form.get("level", "").strip()

    if not name or not category or not level_raw.isdigit():
        flash("Validasi gagal: Nama skill, kategori, dan persentase (1-100) wajib valid.", "error")
        return redirect(url_for("dashboard"))

    level = int(level_raw)
    if level < 1 or level > 100:
        flash("Validasi gagal: Persentase skill harus antara 1 hingga 100.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("INSERT INTO skills (name, category, level) VALUES (?, ?, ?)", (name, category, level))
    conn.commit()
    conn.close()
    flash("Skill baru berhasil ditambahkan!", "success")
    return redirect(url_for("dashboard"))


@app.route("/skills/edit/<int:skill_id>", methods=["POST"])
@login_required
def edit_skill(skill_id):
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    level_raw = request.form.get("level", "").strip()

    if not name or not category or not level_raw.isdigit() or not (1 <= int(level_raw) <= 100):
        flash("Validasi gagal saat memperbarui skill.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("UPDATE skills SET name=?, category=?, level=? WHERE id=?", (name, category, int(level_raw), skill_id))
    conn.commit()
    conn.close()
    flash("Data skill berhasil diperbarui!", "success")
    return redirect(url_for("dashboard"))


@app.route("/skills/delete/<int:skill_id>", methods=["POST"])
@login_required
def delete_skill(skill_id):
    conn = get_db()
    conn.execute("DELETE FROM skills WHERE id=?", (skill_id,))
    conn.commit()
    conn.close()
    flash("Skill berhasil dihapus.", "success")
    return redirect(url_for("dashboard"))


# --- CRUD PROJECTS ---
@app.route("/projects/add", methods=["POST"])
@login_required
def add_project():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    tech_stack = request.form.get("tech_stack", "").strip()
    repo_url = request.form.get("repo_url", "").strip() or "#"
    demo_url = request.form.get("demo_url", "").strip() or "#"

    if not all([title, category, description, tech_stack]):
        flash("Validasi gagal: Judul, kategori, deskripsi, dan tech stack proyek wajib diisi.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("""
        INSERT INTO projects (title, category, description, tech_stack, repo_url, demo_url)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, category, description, tech_stack, repo_url, demo_url))
    conn.commit()
    conn.close()
    flash("Proyek baru berhasil ditambahkan!", "success")
    return redirect(url_for("dashboard"))


@app.route("/projects/edit/<int:project_id>", methods=["POST"])
@login_required
def edit_project(project_id):
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    tech_stack = request.form.get("tech_stack", "").strip()
    repo_url = request.form.get("repo_url", "").strip() or "#"
    demo_url = request.form.get("demo_url", "").strip() or "#"

    if not all([title, category, description, tech_stack]):
        flash("Validasi gagal saat memperbarui proyek.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("""
        UPDATE projects
        SET title=?, category=?, description=?, tech_stack=?, repo_url=?, demo_url=?
        WHERE id=?
    """, (title, category, description, tech_stack, repo_url, demo_url, project_id))
    conn.commit()
    conn.close()
    flash("Proyek berhasil diperbarui!", "success")
    return redirect(url_for("dashboard"))


@app.route("/projects/delete/<int:project_id>", methods=["POST"])
@login_required
def delete_project(project_id):
    conn = get_db()
    conn.execute("DELETE FROM projects WHERE id=?", (project_id,))
    conn.commit()
    conn.close()
    flash("Proyek berhasil dihapus.", "success")
    return redirect(url_for("dashboard"))


# --- CRUD EDUCATION ---
@app.route("/education/add", methods=["POST"])
@login_required
def add_education():
    institution = request.form.get("institution", "").strip()
    major = request.form.get("major", "").strip()
    period = request.form.get("period", "").strip()
    description = request.form.get("description", "").strip()

    if not all([institution, major, period, description]):
        flash("Validasi gagal: Semua field riwayat pendidikan wajib diisi.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("""
        INSERT INTO education (institution, major, period, description)
        VALUES (?, ?, ?, ?)
    """, (institution, major, period, description))
    conn.commit()
    conn.close()
    flash("Riwayat pendidikan berhasil ditambahkan!", "success")
    return redirect(url_for("dashboard"))


@app.route("/education/edit/<int:edu_id>", methods=["POST"])
@login_required
def edit_education(edu_id):
    institution = request.form.get("institution", "").strip()
    major = request.form.get("major", "").strip()
    period = request.form.get("period", "").strip()
    description = request.form.get("description", "").strip()

    if not all([institution, major, period, description]):
        flash("Validasi gagal saat memperbarui pendidikan.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    conn.execute("""
        UPDATE education
        SET institution=?, major=?, period=?, description=?
        WHERE id=?
    """, (institution, major, period, description, edu_id))
    conn.commit()
    conn.close()
    flash("Riwayat pendidikan berhasil diperbarui!", "success")
    return redirect(url_for("dashboard"))


@app.route("/education/delete/<int:edu_id>", methods=["POST"])
@login_required
def delete_education(edu_id):
    conn = get_db()
    conn.execute("DELETE FROM education WHERE id=?", (edu_id,))
    conn.commit()
    conn.close()
    flash("Riwayat pendidikan berhasil dihapus.", "success")
    return redirect(url_for("dashboard"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
