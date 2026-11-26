"""
Simple web front end for the ZUCOT database security prototype.
Run:  python web_app.py   then open  http://127.0.0.1:5000
Each login connects to MySQL as the matching DATABASE user, so the database
itself enforces what each role can do (least privilege), not just the web page.
Sample data only. Local use only.
"""
import secrets
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from passwords import verify_password

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)          # new random key each run
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

DB_NAME = "zucot_records"
CREDENTIALS = {                                  # role -> database account
    "admin":    ("admin_user",    "Admin#2026"),
    "lecturer": ("lecturer_user", "Lect#2026"),
    "student":  ("student_user",  "Stud#2026"),
    "app":      ("app_user",      "App#2026"),   # used only for login lookup and search demo
}

def db(role):
    user, pw = CREDENTIALS[role]
    return mysql.connector.connect(host="localhost", user=user, password=pw, database=DB_NAME)

def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]
app.jinja_env.globals["csrf_token"] = csrf_token

@app.before_request
def check_csrf():
    if request.method == "POST":
        if request.form.get("csrf") != session.get("csrf"):
            abort(400, "Bad CSRF token")

def need_role(*roles):
    if "user" not in session:
        return redirect(url_for("login"))
    if session["role"] not in roles:
        abort(403)

# ---------------- Login (authentication) ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        conn = db("app"); cur = conn.cursor()
        cur.execute("SELECT password_hash, role, student_id FROM app_accounts WHERE username = %s", (username,))
        row = cur.fetchone(); conn.close()
        if row and verify_password(password, row[0]):
            session.clear()
            session.update(user=username, role=row[1], student_id=row[2])
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")      # same message for both cases
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- Dashboard (role based) ----------------
@app.route("/dashboard")
def dashboard():
    r = need_role("admin", "lecturer", "student")
    if r: return r
    role = session["role"]
    conn = db(role); cur = conn.cursor()
    audit = []
    if role == "student":
        cur.execute("SELECT course_code, mark FROM grades WHERE student_id = %s ORDER BY course_code",
                    (session["student_id"],))
        grades = cur.fetchall()
    else:
        cur.execute("SELECT g.grade_id, s.full_name, g.course_code, g.mark "
                    "FROM grades g JOIN students s ON s.student_id = g.student_id ORDER BY g.grade_id")
        grades = cur.fetchall()
    if role == "admin":
        cur.execute("SELECT log_id, logged_at, db_user, action, record_id, old_value, new_value "
                    "FROM audit_log ORDER BY log_id DESC LIMIT 15")
        audit = cur.fetchall()
    conn.close()
    return render_template("dashboard.html", grades=grades, audit=audit)

@app.route("/grade/update", methods=["POST"])
def update_grade():
    r = need_role("lecturer", "admin")
    if r: return r
    try:
        grade_id = int(request.form["grade_id"]); mark = int(request.form["mark"])
        if not 0 <= mark <= 100: raise ValueError
        conn = db(session["role"]); cur = conn.cursor()
        cur.execute("UPDATE grades SET mark = %s WHERE grade_id = %s", (mark, grade_id))
        conn.commit(); conn.close()
        flash(f"Grade {grade_id} updated to {mark}. The change was written to the audit log.", "ok")
    except ValueError:
        flash("Mark must be a whole number from 0 to 100.", "error")
    except mysql.connector.Error as e:
        flash(f"Database refused: {e.msg}", "error")
    return redirect(url_for("dashboard"))

@app.route("/grade/delete", methods=["POST"])
def delete_grade():
    r = need_role("lecturer", "admin")      # lecturers can press the button: the DATABASE says no
    if r: return r
    try:
        conn = db(session["role"]); cur = conn.cursor()
        cur.execute("DELETE FROM grades WHERE grade_id = %s", (int(request.form["grade_id"]),))
        conn.commit(); conn.close()
        flash("Grade deleted (recorded in the audit log).", "ok")
    except (mysql.connector.Error, ValueError) as e:
        flash(f"Database refused: {getattr(e, 'msg', 'invalid input')}", "error")
    return redirect(url_for("dashboard"))

# ---------------- SQL injection demo ----------------
@app.route("/search")
def search():
    r = need_role("admin", "lecturer", "student")
    if r: return r
    q = request.args.get("q", "")
    mode = request.args.get("mode", "secure")
    rows, sql_shown, error = [], "", ""
    if q:
        conn = db("app"); cur = conn.cursor()
        try:
            if mode == "vulnerable":
                sql_shown = "SELECT student_id, full_name, program FROM students WHERE full_name LIKE '%" + q + "%'"
                cur.execute(sql_shown)                       # INSECURE ON PURPOSE (demo)
            else:
                sql_shown = "SELECT student_id, full_name, program FROM students WHERE full_name LIKE %s   -- value sent separately: %" + q + "%"
                cur.execute("SELECT student_id, full_name, program FROM students WHERE full_name LIKE %s", (f"%{q}%",))
            rows = cur.fetchall()
        except mysql.connector.Error as e:
            error = e.msg
        conn.close()
    return render_template("search.html", q=q, mode=mode, rows=rows, sql_shown=sql_shown, error=error)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
