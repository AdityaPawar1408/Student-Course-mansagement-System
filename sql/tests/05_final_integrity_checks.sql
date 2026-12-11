
-- =====================================================
-- Project: Student and Course Management System
-- Module: Final Transaction Integrity Verification
-- Database: scms_transaction_test
-- =====================================================

USE scms_transaction_test;


-- 1. Verify selected database

SELECT DATABASE() AS selected_database;


-- 2. Verify orphan student accounts

SELECT
    'Student-user integrity' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM students AS s
LEFT JOIN users AS u
    ON s.user_id = u.user_id
WHERE u.user_id IS NULL;


-- 3. Verify student-course relationships

SELECT
    'Student-course integrity' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM students AS s
LEFT JOIN courses AS c
    ON s.course_id = c.course_id
WHERE c.course_id IS NULL;


-- 4. Verify student account roles

SELECT
    'Student account role integrity' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM students AS s
INNER JOIN users AS u
    ON s.user_id = u.user_id
WHERE u.role <> 'STUDENT'
   OR u.is_staff = TRUE
   OR u.is_superuser = TRUE;


-- 5. Verify duplicate roll numbers

SELECT
    'Unique student roll numbers' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM (
    SELECT roll_number
    FROM students
    GROUP BY roll_number
    HAVING COUNT(*) > 1
) AS duplicates;


-- 6. Verify duplicate course codes

SELECT
    'Unique course codes' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM (
    SELECT course_code
    FROM courses
    GROUP BY course_code
    HAVING COUNT(*) > 1
) AS duplicates;


-- 7. Verify valid course durations

SELECT
    'Positive course duration' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM courses
WHERE course_duration < 1;


-- 8. Verify unique user email addresses

SELECT
    'Unique user email addresses' AS check_name,
    COUNT(*) AS violations,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM (
    SELECT email
    FROM users
    GROUP BY email
    HAVING COUNT(*) > 1
) AS duplicates;


-- 9. Verify final student fixture state

SELECT
    'Final student fixture state' AS check_name,
    COUNT(*) AS matching_students,
    IF(
        COUNT(*) = 3
        AND (SELECT COUNT(*) FROM students) = 3,
        'PASS', 'FAIL'
    ) AS result
FROM students
WHERE
    (student_id = 1 AND course_id = 1)
    OR
    (student_id = 2 AND course_id = 1)
    OR
    (student_id = 3 AND course_id = 2);


-- 10. Verify testing trigger removal

SELECT
    'Fault-injection trigger cleanup' AS check_name,
    COUNT(*) AS remaining_triggers,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = DATABASE()
AND TRIGGER_NAME = 'trg_tx_test_force_failure';


-- 11. Verify temporary test runner removal

SELECT
    'Temporary test runner cleanup' AS check_name,
    COUNT(*) AS remaining_runners,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE()
AND ROUTINE_NAME IN (
    'sp_test_single_transaction',
    'sp_test_bulk_transaction',
    'sp_test_forced_rollback'
);


-- 12. Verify business procedures

SELECT
    'Business procedure preservation' AS check_name,
    COUNT(*) AS total_procedures,
    IF(COUNT(*) = 9, 'PASS', 'FAIL') AS result
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE()
AND ROUTINE_TYPE = 'PROCEDURE';


-- 13. Verify database views

SELECT
    'Database view preservation' AS check_name,
    COUNT(*) AS total_views,
    IF(COUNT(*) = 5, 'PASS', 'FAIL') AS result
FROM information_schema.VIEWS
WHERE TABLE_SCHEMA = DATABASE();


-- 14. Verify fault injection is disabled

SELECT
    'Fault injection disabled' AS check_name,
    COALESCE(@force_audit_failure, 0) AS flag_value,
    IF(
        COALESCE(@force_audit_failure, 0) = 0,
        'PASS', 'FAIL'
    ) AS result;


-- 15. Verify main database has no test students

SELECT
    'Main database fixture isolation' AS check_name,
    COUNT(*) AS test_students,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM scms_db.students
WHERE roll_number IN (
    'TX001',
    'TX002',
    'TX003'
);


-- 16. Verify main database has no testing trigger

SELECT
    'Main database trigger isolation' AS check_name,
    COUNT(*) AS test_triggers,
    IF(COUNT(*) = 0, 'PASS', 'FAIL') AS result
FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = 'scms_db'
AND TRIGGER_NAME = 'trg_tx_test_force_failure';


-- =====================================================
-- Display final database state
-- =====================================================

SELECT
    student_id,
    roll_number,
    full_name,
    course_id,
    updated_at
FROM students
ORDER BY student_id;


-- Display audit count
-- Five records are expected in the current test run
-- because the earlier unsuccessful attempt is retained.

SELECT COUNT(*) AS total_audit_logs
FROM audit_logs;


-- Verify enrollment statistics

CALL sp_get_course_enrollment(NULL);


-- Verify dashboard statistics

CALL sp_get_dashboard_stats();
