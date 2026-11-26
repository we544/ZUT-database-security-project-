"""Run once (as an admin) to create demo application accounts with hashed passwords."""
import mysql.connector
from passwords import hash_password

ACCOUNTS = [("admin1", "AdminPass!1", "admin", None),
            ("lecturer1", "LectPass!1", "lecturer", None),
            ("mary", "StudPass!1", "student", 1001)]

conn = mysql.connector.connect(host="localhost", user="admin_user",
                               password="Admin#2026", database="zucot_records")
cur = conn.cursor()
cur.execute("DELETE FROM app_accounts")
for user, pw, role, sid in ACCOUNTS:
    cur.execute("INSERT INTO app_accounts (username, password_hash, role, student_id) VALUES (%s,%s,%s,%s)",
                (user, hash_password(pw), role, sid))
conn.commit()
print("Created", len(ACCOUNTS), "accounts. Passwords are stored as salted hashes.")
