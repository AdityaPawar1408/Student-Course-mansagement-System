
-- =====================================================
-- Project: Student and Course Management System
-- Module: Transaction Isolation Demonstration
-- Database: scms_transaction_test
--
-- IMPORTANT:
-- Execute manually using two independent connections.
-- Do not execute the entire file using SOURCE.
-- =====================================================


-- =====================================================
-- TEST 1: READ COMMITTED
-- =====================================================


-- STEP 1: SESSION B
-- Prepare controlled starting state

USE scms_transaction_test;

START TRANSACTION;

UPDATE students
SET course_id = 1,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;


-- STEP 2: SESSION A
-- Configure READ COMMITTED isolation

USE scms_transaction_test;

SET @original_isolation =
    @@SESSION.transaction_isolation;

SET SESSION TRANSACTION ISOLATION LEVEL
    READ COMMITTED;

START TRANSACTION;

SELECT
    student_id,
    course_id AS first_read
FROM students
WHERE student_id = 1;

-- Expected: first_read = 1


-- STEP 3: SESSION B
-- Update student and commit

START TRANSACTION;

UPDATE students
SET course_id = 2,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;

-- Expected: committed course_id = 2


-- STEP 4: SESSION A
-- Read the same record again

SELECT
    student_id,
    course_id AS second_read,
    IF(course_id = 2, 'PASS', 'FAIL')
        AS test_result
FROM students
WHERE student_id = 1;

-- Expected: second_read = 2
-- Expected: PASS

COMMIT;


-- =====================================================
-- TEST 2: REPEATABLE READ
-- =====================================================


-- STEP 5: SESSION B
-- Restore controlled starting state

START TRANSACTION;

UPDATE students
SET course_id = 1,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;


-- STEP 6: SESSION A
-- Configure REPEATABLE READ isolation

SET SESSION TRANSACTION ISOLATION LEVEL
    REPEATABLE READ;

START TRANSACTION;

SELECT
    student_id,
    course_id AS first_read
FROM students
WHERE student_id = 1;

-- Expected: first_read = 1


-- STEP 7: SESSION B
-- Update student and commit

START TRANSACTION;

UPDATE students
SET course_id = 2,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;

-- Expected: committed course_id = 2


-- STEP 8: SESSION A
-- Read again inside the same transaction

SELECT
    student_id,
    course_id AS second_read,
    IF(course_id = 1, 'PASS', 'FAIL')
        AS test_result
FROM students
WHERE student_id = 1;

-- Expected: second_read = 1
-- Expected: PASS


-- STEP 9: SESSION A
-- End transaction and read fresh data

COMMIT;

SELECT
    student_id,
    course_id AS fresh_read,
    IF(course_id = 2, 'PASS', 'FAIL')
        AS test_result
FROM students
WHERE student_id = 1;

-- Expected: fresh_read = 2
-- Expected: PASS


-- =====================================================
-- CLEANUP
-- =====================================================


-- SESSION A
-- Restore original isolation level

SET SESSION transaction_isolation =
    @original_isolation;

SELECT @@SESSION.transaction_isolation;


-- SESSION B
-- Restore student course from SAVEPOINT demonstration

START TRANSACTION;

UPDATE students
SET course_id = 3,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;


-- EITHER SESSION
-- Verify final fixture state

SELECT student_id, course_id
FROM students
ORDER BY student_id;

SELECT COUNT(*) AS total_audit_logs
FROM audit_logs;
