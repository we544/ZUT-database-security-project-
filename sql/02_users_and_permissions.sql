-- Step 2: create database users with different permissions (least privilege)
USE zucot_records;
DROP USER IF EXISTS 'admin_user'@'localhost';
DROP USER IF EXISTS 'lecturer_user'@'localhost';
DROP USER IF EXISTS 'student_user'@'localhost';
DROP USER IF EXISTS 'app_user'@'localhost';

CREATE USER 'admin_user'@'localhost'    IDENTIFIED BY 'Admin#2026';
CREATE USER 'lecturer_user'@'localhost' IDENTIFIED BY 'Lect#2026';
CREATE USER 'student_user'@'localhost'  IDENTIFIED BY 'Stud#2026';
CREATE USER 'app_user'@'localhost'      IDENTIFIED BY 'App#2026';

-- Admin: full control of this one database only
GRANT ALL PRIVILEGES ON zucot_records.* TO 'admin_user'@'localhost';

-- Lecturer: read students, read/add/change grades. Cannot delete, cannot touch the audit log.
GRANT SELECT ON zucot_records.students TO 'lecturer_user'@'localhost';
GRANT SELECT, INSERT, UPDATE ON zucot_records.grades TO 'lecturer_user'@'localhost';

-- Student: column-level access (no email), read only.
GRANT SELECT (student_id, full_name, program) ON zucot_records.students TO 'student_user'@'localhost';
GRANT SELECT (student_id, course_code, mark) ON zucot_records.grades   TO 'student_user'@'localhost';

-- Application account used by the Python demo: only what the app needs
GRANT SELECT ON zucot_records.students     TO 'app_user'@'localhost';
GRANT SELECT ON zucot_records.app_accounts TO 'app_user'@'localhost';

FLUSH PRIVILEGES;
