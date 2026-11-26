"""
SQL injection demo: VULNERABLE (string concatenation) vs SECURE (parameterised queries).
Runs only against the zucot_records database created for this assignment, using sample data.
"""
import mysql.connector
from config import DB
from passwords import verify_password

conn = mysql.connector.connect(**DB)
cur = conn.cursor()

# ---------- 1. Search students by name ----------
def search_vulnerable(name):
    sql = "SELECT student_id, full_name, program FROM students WHERE full_name LIKE '%" + name + "%'"
    print("   SQL sent:", sql)
    cur.execute(sql)
    return cur.fetchall()

def search_secure(name):
    sql = "SELECT student_id, full_name, program FROM students WHERE full_name LIKE %s"
    cur.execute(sql, (f"%{name}%",))       # the value is sent separately, never parsed as SQL
    return cur.fetchall()

# ---------- 2. Login check ----------
def login_vulnerable(username, password):
    # Insecure on purpose: compares the plain password inside a concatenated query
    sql = ("SELECT username, role FROM app_accounts WHERE username = '" + username +
           "' AND password_hash = '" + password + "'")
    print("   SQL sent:", sql)
    cur.execute(sql)
    return cur.fetchone()

def login_secure(username, password):
    cur.execute("SELECT password_hash, role FROM app_accounts WHERE username = %s", (username,))
    row = cur.fetchone()
    if row and verify_password(password, row[0]):
        return (username, row[1])
    return None

def show(title):
    print("\n" + "=" * 70 + "\n" + title + "\n" + "=" * 70)

# ---------------- Attack 1: dump the whole table ----------------
show("ATTACK 1: tautology in search box  ->  zzz' OR 1=1 -- ")
payload = "zzz' OR 1=1 -- "
print("VULNERABLE search:")
rows = search_vulnerable(payload); print("   rows returned:", len(rows), "(all students leaked)")
print("SECURE search:")
rows = search_secure(payload);     print("   rows returned:", len(rows), "(payload treated as plain text)")

# ---------------- Attack 2: read another table with UNION ----------------
show("ATTACK 2: UNION injection to read the accounts table")
payload = "zzz' UNION SELECT 0, username, role FROM app_accounts -- "
print("VULNERABLE search:")
for r in search_vulnerable(payload): print("   leaked:", r)
print("SECURE search:")
print("   rows returned:", len(search_secure(payload)))

# ---------------- Attack 3: log in without a password ----------------
show("ATTACK 3: login bypass  ->  username  admin1' --")
print("VULNERABLE login:")
print("   result:", login_vulnerable("admin1' -- ", "wrong-password"), "(logged in with no password!)")
print("SECURE login:")
print("   result:", login_secure("admin1' -- ", "wrong-password"))
print("SECURE login with real password:")
print("   result:", login_secure("admin1", "AdminPass!1"))

# ---------------- Defence in depth ----------------
show("DEFENCE IN DEPTH: even a successful injection is limited by least privilege")
try:
    cur.execute("DELETE FROM students")
except mysql.connector.Error as e:
    print("app_user tried DELETE FROM students ->", e.msg)
conn.close()
