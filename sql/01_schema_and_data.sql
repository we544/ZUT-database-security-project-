-- BIT3360 Advanced Databases - Database Security prototype
-- Step 1: create the database, tables and sample data (all fictional)
DROP DATABASE IF EXISTS zucot_records;
CREATE DATABASE zucot_records CHARACTER SET utf8mb4;
USE zucot_records;

CREATE TABLE students (
  student_id   INT PRIMARY KEY,
  full_name    VARCHAR(80)  NOT NULL,
  email        VARCHAR(100) NOT NULL,
  program      VARCHAR(20)  NOT NULL,
  year_of_study TINYINT     NOT NULL
);

CREATE TABLE grades (
  grade_id    INT AUTO_INCREMENT PRIMARY KEY,
  student_id  INT         NOT NULL,
  course_code VARCHAR(10) NOT NULL,
  mark        TINYINT UNSIGNED NOT NULL CHECK (mark <= 100),
  FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- Application login accounts (passwords are stored as salted PBKDF2 hashes, never plain text)
CREATE TABLE app_accounts (
  username      VARCHAR(40) PRIMARY KEY,
  password_hash VARCHAR(200) NOT NULL,
  role          ENUM('admin','lecturer','student') NOT NULL,
  student_id    INT NULL          -- links a student login to their own student record
);

CREATE TABLE audit_log (
  log_id     INT AUTO_INCREMENT PRIMARY KEY,
  logged_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  db_user    VARCHAR(100) NOT NULL,
  action     ENUM('INSERT','UPDATE','DELETE') NOT NULL,
  table_name VARCHAR(40)  NOT NULL,
  record_id  INT,
  old_value  VARCHAR(200),
  new_value  VARCHAR(200)
);

INSERT INTO students VALUES
 (1001,'Mary Banda','mary.banda@example.com','BIT',3),
 (1002,'Joseph Phiri','joseph.phiri@example.com','BIT',3),
 (1003,'Grace Mulenga','grace.mulenga@example.com','BCS',2),
 (1004,'Peter Zulu','peter.zulu@example.com','BCS',2),
 (1005,'Ruth Chanda','ruth.chanda@example.com','BIT',1);

INSERT INTO grades (student_id, course_code, mark) VALUES
 (1001,'BIT3360',78),(1001,'BIT3310',65),
 (1002,'BIT3360',55),(1002,'BIT3310',72),
 (1003,'BCS2210',81),(1004,'BCS2210',49),(1005,'BIT1110',90);
-- app_accounts rows are created by app/setup_accounts.py (it hashes the passwords)
