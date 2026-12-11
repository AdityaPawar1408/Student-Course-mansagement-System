
-- =====================================================
-- Project: Student and Course Management System
-- Module: Database Transaction Demonstration
-- Purpose: SAVEPOINT and Partial Rollback
-- Database: scms_transaction_test
-- =====================================================

USE scms_transaction_test;

DROP PROCEDURE IF EXISTS sp_demo_savepoint;

DELIMITER $$

CREATE PROCEDURE sp_demo_savepoint()
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN

    -- Original student state

    DECLARE v_student1_original BIGINT DEFAULT NULL;
    DECLARE v_student2_original BIGINT DEFAULT NULL;

    DECLARE v_student1_target BIGINT DEFAULT 3;
    DECLARE v_student2_target BIGINT DEFAULT 2;

    -- Temporary and final student state

    DECLARE v_student1_temporary BIGINT;
    DECLARE v_student2_temporary BIGINT;

    DECLARE v_student1_final BIGINT;
    DECLARE v_student2_final BIGINT;

    -- Audit verification

    DECLARE v_audit_before BIGINT;
    DECLARE v_audit_during BIGINT;
    DECLARE v_audit_after BIGINT;

    DECLARE v_first_audit_id BIGINT;
    DECLARE v_second_audit_id BIGINT;

    DECLARE v_first_audit_exists INT;
    DECLARE v_second_audit_exists INT;

    -- Timestamp verification

    DECLARE v_student2_original_time DATETIME(6);
    DECLARE v_student2_final_time DATETIME(6);

    -- Automatically roll back unexpected failures

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;


    START TRANSACTION;


    -- Step 1: Lock both student records

    SELECT course_id
    INTO v_student1_original
    FROM students
    WHERE student_id = 1
    FOR UPDATE;

    SELECT course_id, updated_at
    INTO v_student2_original,
         v_student2_original_time
    FROM students
    WHERE student_id = 2
    FOR UPDATE;


    -- Validate initial state

    IF v_student1_original IS NULL
       OR v_student1_original <> 2
       OR v_student2_original IS NULL
       OR v_student2_original <> 1 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Unexpected initial student course assignments';

    END IF;


    SELECT COUNT(*)
    INTO v_audit_before
    FROM audit_logs;


    -- Display original state

    SELECT
        'BEFORE TRANSACTION' AS stage,
        v_student1_original AS student1_course,
        v_student2_original AS student2_course,
        v_audit_before AS audit_count;


    -- Step 2: Reassign Student 1

    UPDATE students
    SET
        course_id = v_student1_target,
        updated_at = UTC_TIMESTAMP(6)
    WHERE student_id = 1;


    -- Insert audit record for Student 1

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
            'old_course_id', v_student1_original,
            'new_course_id', v_student1_target
        ),
        UTC_TIMESTAMP(6)
    );

    SET v_first_audit_id = LAST_INSERT_ID();


    -- Step 3: Create savepoint

    SAVEPOINT after_first_update;


    -- Step 4: Reassign Student 2

    UPDATE students
    SET
        course_id = v_student2_target,
        updated_at = UTC_TIMESTAMP(6)
    WHERE student_id = 2;


    -- Insert audit record for Student 2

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
        2,
        JSON_OBJECT(
            'old_course_id', v_student2_original,
            'new_course_id', v_student2_target
        ),
        UTC_TIMESTAMP(6)
    );

    SET v_second_audit_id = LAST_INSERT_ID();


    -- Step 5: Inspect temporary changes

    SELECT course_id
    INTO v_student1_temporary
    FROM students
    WHERE student_id = 1;

    SELECT course_id
    INTO v_student2_temporary
    FROM students
    WHERE student_id = 2;

    SELECT COUNT(*)
    INTO v_audit_during
    FROM audit_logs;

    SELECT
        'BEFORE PARTIAL ROLLBACK' AS stage,
        v_student1_temporary AS student1_course,
        v_student2_temporary AS student2_course,
        v_audit_during AS audit_count;


    -- Step 6: Undo only Student 2 operations

    ROLLBACK TO SAVEPOINT after_first_update;


    -- Inspect remaining transaction changes

    SELECT
        'AFTER PARTIAL ROLLBACK' AS stage,
        (SELECT course_id FROM students
         WHERE student_id = 1) AS student1_course,

        (SELECT course_id FROM students
         WHERE student_id = 2) AS student2_course,

        (SELECT COUNT(*) FROM audit_logs)
            AS audit_count;


    -- Step 7: Remove savepoint

    RELEASE SAVEPOINT after_first_update;


    -- Step 8: Commit remaining changes

    COMMIT;


    -- Step 9: Verify final committed state

    SELECT course_id
    INTO v_student1_final
    FROM students
    WHERE student_id = 1;

    SELECT course_id, updated_at
    INTO v_student2_final,
         v_student2_final_time
    FROM students
    WHERE student_id = 2;

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    SELECT COUNT(*)
    INTO v_first_audit_exists
    FROM audit_logs
    WHERE audit_id = v_first_audit_id;

    SELECT COUNT(*)
    INTO v_second_audit_exists
    FROM audit_logs
    WHERE audit_id = v_second_audit_id;


    -- Display final state

    SELECT
        'AFTER COMMIT' AS stage,
        v_student1_final AS student1_course,
        v_student2_final AS student2_course,
        v_audit_after AS audit_count;


    -- Step 10: Automated verification checks

    SELECT
        'Both temporary student updates executed'
            AS test_name,
        IF(
            v_student1_temporary = v_student1_target
            AND v_student2_temporary = v_student2_target,
            'PASS', 'FAIL'
        ) AS result

    UNION ALL

    SELECT
        'Both temporary audit records inserted',
        IF(
            v_audit_during = v_audit_before + 2,
            'PASS', 'FAIL'
        )

    UNION ALL

    SELECT
        'Student 1 reassignment preserved',
        IF(
            v_student1_final = v_student1_target,
            'PASS', 'FAIL'
        )

    UNION ALL

    SELECT
        'Student 2 reassignment rolled back',
        IF(
            v_student2_final = v_student2_original,
            'PASS', 'FAIL'
        )

    UNION ALL

    SELECT
        'Student 1 audit record preserved',
        IF(
            v_first_audit_exists = 1,
            'PASS', 'FAIL'
        )

    UNION ALL

    SELECT
        'Student 2 audit record rolled back',
        IF(
            v_second_audit_exists = 0,
            'PASS', 'FAIL'
        )

    UNION ALL

    SELECT
        'Student 2 timestamp restored',
        IF(
            v_student2_final_time
                = v_student2_original_time,
            'PASS', 'FAIL'
        )

    UNION ALL

    SELECT
        'Final audit count is consistent',
        IF(
            v_audit_after = v_audit_before + 1,
            'PASS', 'FAIL'
        );

END$$

DELIMITER ;


-- Execute demonstration

CALL sp_demo_savepoint();


-- Remove temporary demonstration procedure

DROP PROCEDURE sp_demo_savepoint;
