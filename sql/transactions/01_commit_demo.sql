
-- =====================================================
-- Project: Student and Course Management System
-- Module: Database Transaction Demonstration
-- Purpose: Successful COMMIT and Audit Consistency
-- Database: scms_transaction_test
-- =====================================================

USE scms_transaction_test;

DROP PROCEDURE IF EXISTS sp_demo_commit;

DELIMITER $$

CREATE PROCEDURE sp_demo_commit()
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN

    DECLARE v_old_course_id BIGINT DEFAULT NULL;
    DECLARE v_new_course_id BIGINT DEFAULT 2;
    DECLARE v_audit_before BIGINT DEFAULT 0;
    DECLARE v_audit_after BIGINT DEFAULT 0;
    DECLARE v_current_course BIGINT DEFAULT NULL;

    -- Automatically roll back unexpected failures

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Lock the student record

    SELECT course_id
    INTO v_old_course_id
    FROM students
    WHERE student_id = 1
    FOR UPDATE;

    -- Validate starting state

    IF v_old_course_id IS NULL
       OR v_old_course_id <> 1 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Student must initially belong to course 1';

    END IF;

    -- Capture audit count before operation

    SELECT COUNT(*)
    INTO v_audit_before
    FROM audit_logs;

    -- Display original state

    SELECT
        'BEFORE TRANSACTION' AS stage,
        1 AS student_id,
        v_old_course_id AS course_id,
        v_audit_before AS audit_count;

    -- Operation 1: Update student course

    UPDATE students
    SET
        course_id = v_new_course_id,
        updated_at = UTC_TIMESTAMP(6)
    WHERE student_id = 1;

    -- Operation 2: Create audit record

    INSERT INTO audit_logs (
        actor_id,
        actor_id_snapshot,
        action,
        resource_type,
        resource_id,
        metadata,
        created_at
    )
    VALUES (
        1,
        1,
        'REASSIGN',
        'STUDENT',
        1,
        JSON_OBJECT(
            'old_course_id', v_old_course_id,
            'new_course_id', v_new_course_id
        ),
        UTC_TIMESTAMP(6)
    );

    -- Save both operations permanently

    COMMIT;

    -- Verify committed student course

    SELECT course_id
    INTO v_current_course
    FROM students
    WHERE student_id = 1;

    -- Verify committed audit record

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    -- Display final state

    SELECT
        'AFTER COMMIT' AS stage,
        1 AS student_id,
        v_current_course AS course_id,
        v_audit_after AS audit_count;

    -- Verify transaction results

    SELECT
        'Student course reassignment' AS test_name,
        IF(
            v_current_course = v_new_course_id,
            'PASS',
            'FAIL'
        ) AS result

    UNION ALL

    SELECT
        'Audit record persistence',
        IF(
            v_audit_after = v_audit_before + 1,
            'PASS',
            'FAIL'
        )

    UNION ALL

    SELECT
        'Transaction consistency',
        IF(
            v_current_course = v_new_course_id
            AND v_audit_after = v_audit_before + 1,
            'PASS',
            'FAIL'
        );

END$$

DELIMITER ;

-- Execute transaction demonstration

CALL sp_demo_commit();

-- Remove temporary demonstration procedure

DROP PROCEDURE sp_demo_commit;
