-- Step 4: demonstration. Run each block while connected as the user named in the heading.
-- Expected result is written beside each statement.

-- ===== Connected as lecturer_user =====
SELECT * FROM students;                                   -- ALLOWED
UPDATE grades SET mark = 60 WHERE grade_id = 3;           -- ALLOWED (logged in audit_log)
INSERT INTO grades (student_id, course_code, mark) VALUES (1005,'BIT1120',70);  -- ALLOWED
DELETE FROM grades WHERE grade_id = 3;                    -- DENIED  (no DELETE privilege)
SELECT * FROM audit_log;                                  -- DENIED  (no privilege on audit_log)
DROP TABLE students;                                      -- DENIED

-- ===== Connected as student_user =====
SELECT student_id, full_name, program FROM students;      -- ALLOWED (permitted columns)
SELECT email FROM students;                               -- DENIED  (column not granted)
SELECT course_code, mark FROM grades;                     -- ALLOWED
UPDATE grades SET mark = 100 WHERE grade_id = 3;          -- DENIED
DELETE FROM students;                                     -- DENIED

-- ===== Connected as admin_user =====
SELECT * FROM audit_log;                                  -- ALLOWED (shows lecturer's changes)
DELETE FROM grades WHERE grade_id = 3;                    -- ALLOWED (logged)
SELECT * FROM mysql.user;                                 -- DENIED  (admin is limited to zucot_records)
