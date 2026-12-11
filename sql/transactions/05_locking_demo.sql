
-- =====================================================
-- Project: Student and Course Management System
-- Module: Row-Level Locking and Concurrency Control
-- Database: scms_transaction_test
--
-- Execute manually in two independent MySQL sessions.
-- Do not execute the entire file using SOURCE.
-- =====================================================


-- =====================================================
-- STEP 1: SESSION A
-- Acquire an exclusive row lock
-- =====================================================

USE scms_transaction_test;

START TRANSACTION;

SELECT student_id, full_name, course_id
FROM students
WHERE student_id = 1
FOR UPDATE;

-- Student 1 is now locked.
-- Do not commit this transaction yet.


-- =====================================================
-- STEP 2: SESSION B
-- Configure a short lock wait timeout
-- =====================================================

USE scms_transaction_test;

SET @original_lock_timeout =
    @@SESSION.innodb_lock_wait_timeout;

SET SESSION innodb_lock_wait_timeout = 5;


-- =====================================================
-- STEP 3: SESSION B
-- Attempt to update the locked student
-- =====================================================

START TRANSACTION;

UPDATE students
SET course_id = 1,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

-- Expected after approximately five seconds:
-- ERROR 1205 (HY000):
-- Lock wait timeout exceeded;
-- try restarting transaction.

ROLLBACK;


-- =====================================================
-- STEP 4: SESSION B
-- Verify failed update did not change the student
-- =====================================================

SELECT
    student_id,
    course_id,
    IF(course_id = 3, 'PASS', 'FAIL')
        AS lock_protection_test
FROM students
WHERE student_id = 1;


-- =====================================================
-- STEP 5: SESSION B
-- Verify an unrelated student can still be updated
-- =====================================================

START TRANSACTION;

UPDATE students
SET course_id = 2,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 2;

SELECT
    student_id,
    course_id,
    IF(course_id = 2, 'PASS', 'FAIL')
        AS independent_row_test
FROM students
WHERE student_id = 2;

ROLLBACK;

-- Student 2 should return to course 1.


-- =====================================================
-- STEP 6: SESSION A
-- Release the row lock
-- =====================================================

COMMIT;


-- =====================================================
-- STEP 7: SESSION B
-- Retry the previously blocked operation
-- =====================================================

START TRANSACTION;

UPDATE students
SET course_id = 1,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;

SELECT
    student_id,
    course_id,
    IF(course_id = 1, 'PASS', 'FAIL')
        AS lock_release_test
FROM students
WHERE student_id = 1;


-- =====================================================
-- STEP 8: SESSION B
-- Restore original test fixtures
-- =====================================================

START TRANSACTION;

UPDATE students
SET course_id = 3,
    updated_at = UTC_TIMESTAMP(6)
WHERE student_id = 1;

COMMIT;

SET SESSION innodb_lock_wait_timeout =
    @original_lock_timeout;


-- =====================================================
-- STEP 9: EITHER SESSION
-- Final verification
-- =====================================================

SELECT
    student_id,
    course_id,
    IF(
        (student_id = 1 AND course_id = 3)
        OR
        (student_id = 2 AND course_id = 1)
        OR
        (student_id = 3 AND course_id = 2),
        'PASS',
        'FAIL'
    ) AS fixture_restoration_test
FROM students
ORDER BY student_id;

SELECT
    COUNT(*) AS total_audit_logs,
    IF(COUNT(*) = 2, 'PASS', 'FAIL')
        AS audit_count_test
FROM audit_logs;
