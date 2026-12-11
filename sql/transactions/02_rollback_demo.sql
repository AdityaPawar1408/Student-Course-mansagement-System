
-- =====================================================
-- Project: Student and Course Management System
-- Module: Database Transaction Demonstration
-- Purpose: Complete ROLLBACK and Audit Consistency
-- Database: scms_transaction_test
-- =====================================================

USE scms_transaction_test;

DROP PROCEDURE IF EXISTS sp_demo_rollback;

DELIMITER $$

CREATE PROCEDURE sp_demo_rollback()
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN

    DECLARE v_original_course BIGINT DEFAULT NULL;
    DECLARE v_target_course BIGINT DEFAULT 3;

    DECLARE v_temporary_course BIGINT DEFAULT NULL;
    DECLARE v_final_course BIGINT DEFAULT NULL;

    DECLARE v_audit_before BIGINT DEFAULT 0;
    DECLARE v_audit_during BIGINT DEFAULT 0;
    DECLARE v_audit_after BIGINT DEFAULT 0;

    DECLARE v_original_timestamp DATETIME(6);
    DECLARE v_final_timestamp DATETIME(6);

    -- Automatically handle unexpected failures

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;


    START TRANSACTION;


    -- Step 1: Lock student and capture original state

    SELECT course_id, updated_at
    INTO v_original_course, v_original_timestamp
    FROM students
    WHERE student_id = 1
    FOR UPDATE;


    -- Validate starting state

    IF v_original_course IS NULL
       OR v_original_course <> 2 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Student must initially belong to course 2';

    END IF;


    SELECT COUNT(*)
    INTO v_audit_before
    FROM audit_logs;


    -- Display original database state

    SELECT
        'BEFORE UPDATE' AS stage,
        1 AS student_id,
        v_original_course AS course_id,
        v_audit_before AS audit_count,
        v_original_timestamp AS updated_at;


    -- Step 2: Temporarily reassign student

    UPDATE students
    SET
        course_id = v_target_course,
        updated_at = UTC_TIMESTAMP(6)
    WHERE student_id = 1;


    -- Step 3: Insert temporary audit record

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
            'old_course_id', v_original_course,
            'new_course_id', v_target_course
        ),
        UTC_TIMESTAMP(6)
    );


    -- Step 4: Inspect uncommitted changes

    SELECT course_id
    INTO v_temporary_course
    FROM students
    WHERE student_id = 1;


    SELECT COUNT(*)
    INTO v_audit_during
    FROM audit_logs;


    SELECT
        'BEFORE ROLLBACK' AS stage,
        1 AS student_id,
        v_temporary_course AS course_id,
        v_audit_during AS audit_count;


    -- Step 5: Cancel the entire transaction

    ROLLBACK;


    -- Step 6: Verify restored student state

    SELECT course_id, updated_at
    INTO v_final_course, v_final_timestamp
    FROM students
    WHERE student_id = 1;


    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;


    SELECT
        'AFTER ROLLBACK' AS stage,
        1 AS student_id,
        v_final_course AS course_id,
        v_audit_after AS audit_count,
        v_final_timestamp AS updated_at;


    -- Step 7: Automated verification checks

    SELECT
        'Temporary student update executed' AS test_name,
        IF(
            v_temporary_course = v_target_course,
            'PASS',
            'FAIL'
        ) AS result

    UNION ALL

    SELECT
        'Temporary audit insertion executed',
        IF(
            v_audit_during = v_audit_before + 1,
            'PASS',
            'FAIL'
        )

    UNION ALL

    SELECT
        'Original student course restored',
        IF(
            v_final_course = v_original_course,
            'PASS',
            'FAIL'
        )

    UNION ALL

    SELECT
        'Temporary audit insertion rolled back',
        IF(
            v_audit_after = v_audit_before,
            'PASS',
            'FAIL'
        )

    UNION ALL

    SELECT
        'Original update timestamp restored',
        IF(
            v_final_timestamp = v_original_timestamp,
            'PASS',
            'FAIL'
        )

    UNION ALL

    SELECT
        'Complete transaction atomicity',
        IF(
            v_temporary_course = v_target_course
            AND v_audit_during = v_audit_before + 1
            AND v_final_course = v_original_course
            AND v_audit_after = v_audit_before
            AND v_final_timestamp = v_original_timestamp,
            'PASS',
            'FAIL'
        );

END$$

DELIMITER ;


-- Execute demonstration

CALL sp_demo_rollback();


-- Remove temporary demonstration procedure

DROP PROCEDURE sp_demo_rollback;

