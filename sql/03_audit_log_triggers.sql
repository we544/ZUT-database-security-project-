-- Step 3: audit log. Triggers record who changed which grade, and the old/new value.
USE zucot_records;
DROP TRIGGER IF EXISTS trg_grades_insert;
DROP TRIGGER IF EXISTS trg_grades_update;
DROP TRIGGER IF EXISTS trg_grades_delete;
DELIMITER //
CREATE TRIGGER trg_grades_insert AFTER INSERT ON grades FOR EACH ROW
BEGIN
  INSERT INTO audit_log (db_user, action, table_name, record_id, new_value)
  VALUES (USER(), 'INSERT', 'grades', NEW.grade_id, CONCAT(NEW.course_code, '=', NEW.mark));
END//
CREATE TRIGGER trg_grades_update AFTER UPDATE ON grades FOR EACH ROW
BEGIN
  INSERT INTO audit_log (db_user, action, table_name, record_id, old_value, new_value)
  VALUES (USER(), 'UPDATE', 'grades', NEW.grade_id,
          CONCAT(OLD.course_code, '=', OLD.mark), CONCAT(NEW.course_code, '=', NEW.mark));
END//
CREATE TRIGGER trg_grades_delete AFTER DELETE ON grades FOR EACH ROW
BEGIN
  INSERT INTO audit_log (db_user, action, table_name, record_id, old_value)
  VALUES (USER(), 'DELETE', 'grades', OLD.grade_id, CONCAT(OLD.course_code, '=', OLD.mark));
END//
DELIMITER ;
