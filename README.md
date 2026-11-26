# BIT3360 Database Security Prototype (MySQL / MariaDB + Python)

Student-record database that demonstrates: (1) users with different permissions,
(2) parameterised queries vs SQL injection, (3) an audit log built with triggers,
(4) salted password hashing. All data is sample data. Run only on this practice database.

## Requirements
- MySQL 8 or MariaDB 10.x, Python 3.9+, `pip install mysql-connector-python flask`

## Run (from this folder, as a MySQL admin such as root)
```
mysql -u root -p < sql/01_schema_and_data.sql
mysql -u root -p < sql/02_users_and_permissions.sql
mysql -u root -p < sql/03_audit_log_triggers.sql
cd app
python setup_accounts.py       # creates hashed app logins
python injection_demo.py       # vulnerable vs secure comparison
```
Then follow `sql/04_permission_demo.sql`, connecting as each user:
```
mysql -u lecturer_user -p zucot_records     (password Lect#2026)
mysql -u student_user  -p zucot_records     (password Stud#2026)
mysql -u admin_user    -p zucot_records     (password Admin#2026)
```

## Web front end (optional)
After loading the SQL files and running `python setup_accounts.py`:
```
cd app
python web_app.py
```
Open http://127.0.0.1:5000 and log in with:
| Login | Password | Role |
|---|---|---|
| admin1 | AdminPass!1 | admin: sees all grades and the audit log, can delete |
| lecturer1 | LectPass!1 | lecturer: can update marks; Delete is refused by the database |
| mary | StudPass!1 | student: sees only her own grades |

The **Search** page lets you run the same input in Vulnerable and Secure mode and shows the SQL used.
Each login connects to the database as the matching database user, so the database enforces the permissions.
Also included: hashed-password login, CSRF tokens, input validation. Local demo only (no HTTPS, no login rate limit).

## Files
- sql/01 schema + sample data | 02 users and privileges | 03 audit triggers | 04 demo statements
- app/passwords.py (PBKDF2 hashing), setup_accounts.py, injection_demo.py, config.py
- app/web_app.py + app/templates/ (web front end)

## Permission matrix
| User | students | grades | audit_log |
|---|---|---|---|
| admin_user | all | all | all |
| lecturer_user | read | read, insert, update (no delete) | none |
| student_user | read (no email column) | read (no row ids) | none |
| app_user | read | none | none (also reads app_accounts) |

Demo passwords are for this practice database only; never reuse them anywhere real.
