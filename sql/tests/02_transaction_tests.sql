
-- =====================================================
-- Project: Student and Course Management System
-- Module: Automated Single Transaction Tests
-- Database: scms_transaction_test
-- Total test cases: 6
-- =====================================================

USE scms_transaction_test;

DROP PROCEDURE IF EXISTS sp_test_single_transaction;

DELIMITER $$

CREATE PROCEDURE sp_test_single_transaction()
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN

    DECLARE v_course BIGINT;
    DECLARE v_audit_before BIGINT;
    DECLARE v_audit_after BIGINT;
    DECLARE v_matching_audits BIGINT;
    DECLARE v_last_audit_id BIGINT;

    DECLARE v_error_received BOOLEAN DEFAULT FALSE;
    DECLARE v_error_message VARCHAR(255);

    DECLARE v_timestamp_before DATETIME(6);
    DECLARE v_timestamp_after DATETIME(6);

    DECLARE v_total INT;
    DECLARE v_passed INT;
    DECLARE v_failed INT;


    -- Cleanup handler for unexpected errors

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        DROP TEMPORARY TABLE IF EXISTS tx_results;
        RESIGNAL;
    END;


    -- Create temporary test result table

    DROP TEMPORARY TABLE IF EXISTS tx_results;

    CREATE TEMPORARY TABLE tx_results (
        test_id VARCHAR(20) PRIMARY KEY,
        test_name VARCHAR(150) NOT NULL,
        result VARCHAR(10) NOT NULL,
        details VARCHAR(255)
    );


    -- =================================================
    -- Prepare controlled test fixtures
    -- =================================================

    START TRANSACTION;

    UPDATE students
    SET course_id = 1,
        updated_at = UTC_TIMESTAMP(6)
    WHERE student_id = 1;

    COMMIT;


    SELECT COUNT(*)
    INTO v_audit_before
    FROM audit_logs;

    SELECT COALESCE(MAX(audit_id), 0)
    INTO v_last_audit_id
    FROM audit_logs;


    -- =================================================
    -- STX-01: Successful student reassignment
    -- =================================================

    CALL sp_reassign_student_course(1, 2, 1);

    SELECT course_id
    INTO v_course
    FROM students
    WHERE student_id = 1;

    INSERT INTO tx_results
    VALUES (
        'STX-01',
        'Successful student reassignment',
        IF(v_course = 2, 'PASS', 'FAIL'),
        CONCAT('Actual course ID: ', v_course)
    );


    -- =================================================
    -- STX-02: Successful audit insertion
    -- =================================================

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    SELECT COUNT(*)
    INTO v_matching_audits
    FROM audit_logs
    WHERE audit_id > v_last_audit_id
      AND actor_id_snapshot = 1
      AND action = 'REASSIGN'
      AND resource_type = 'STUDENT'
      AND resource_id = 1
      AND JSON_EXTRACT(
          metadata, '$.old_course_id'
      ) = 1
      AND JSON_EXTRACT(
          metadata, '$.new_course_id'
      ) = 2;

    INSERT INTO tx_results
    VALUES (
        'STX-02',
        'Successful operation audit consistency',
        IF(
            v_audit_after = v_audit_before + 1
            AND v_matching_audits = 1,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'New audit records: ',
            v_audit_after - v_audit_before,
            '; Matching records: ',
            v_matching_audits
        )
    );


    -- =================================================
    -- STX-03: Reassigning to the same course
    -- =================================================

    SET v_audit_before = v_audit_after;

    SELECT updated_at
    INTO v_timestamp_before
    FROM students
    WHERE student_id = 1;

    CALL sp_reassign_student_course(1, 2, 1);

    SELECT course_id, updated_at
    INTO v_course, v_timestamp_after
    FROM students
    WHERE student_id = 1;

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    INSERT INTO tx_results
    VALUES (
        'STX-03',
        'Same-course reassignment is a no-op',
        IF(
            v_course = 2
            AND v_audit_after = v_audit_before
            AND v_timestamp_after = v_timestamp_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Additional audit records: ',
            v_audit_after - v_audit_before
        )
    );


    -- =================================================
    -- STX-04: Invalid target course rejection
    -- =================================================

    SET v_error_received = FALSE;
    SET v_error_message = NULL;

    BEGIN

        DECLARE CONTINUE HANDLER FOR SQLSTATE '45000'
        BEGIN
            GET DIAGNOSTICS CONDITION 1
                v_error_message = MESSAGE_TEXT;

            SET v_error_received = TRUE;
        END;

        CALL sp_reassign_student_course(
            1, 999999, 1
        );

    END;

    INSERT INTO tx_results
    VALUES (
        'STX-04',
        'Invalid target course rejected',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Target course does not exist',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- STX-05: State preserved after invalid course
    -- =================================================

    SELECT course_id, updated_at
    INTO v_course, v_timestamp_after
    FROM students
    WHERE student_id = 1;

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    INSERT INTO tx_results
    VALUES (
        'STX-05',
        'Invalid course request preserves state',
        IF(
            v_course = 2
            AND v_audit_after = v_audit_before
            AND v_timestamp_after = v_timestamp_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Course ID: ', v_course,
            '; Audit difference: ',
            v_audit_after - v_audit_before
        )
    );


    -- =================================================
    -- STX-06: Unauthorized actor rejection
    -- =================================================

    SET v_error_received = FALSE;
    SET v_error_message = NULL;

    BEGIN

        DECLARE CONTINUE HANDLER FOR SQLSTATE '45000'
        BEGIN
            GET DIAGNOSTICS CONDITION 1
                v_error_message = MESSAGE_TEXT;

            SET v_error_received = TRUE;
        END;

        -- Actor 2 is a student, not an administrator

        CALL sp_reassign_student_course(1, 3, 2);

    END;

    SELECT course_id, updated_at
    INTO v_course, v_timestamp_after
    FROM students
    WHERE student_id = 1;

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    INSERT INTO tx_results
    VALUES (
        'STX-06',
        'Unauthorized actor rejected without changes',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Active administrator account required'
            AND v_course = 2
            AND v_audit_after = v_audit_before
            AND v_timestamp_after = v_timestamp_before,
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- Display individual test results
    -- =================================================

    SELECT
        test_id,
        test_name,
        result,
        details
    FROM tx_results
    ORDER BY test_id;


    -- =================================================
    -- Calculate test summary
    -- =================================================

    SELECT COUNT(*)
    INTO v_total
    FROM tx_results;

    SELECT COUNT(*)
    INTO v_passed
    FROM tx_results
    WHERE result = 'PASS';

    SELECT COUNT(*)
    INTO v_failed
    FROM tx_results
    WHERE result = 'FAIL';

    SELECT
        v_total AS total_tests,
        v_passed AS passed_tests,
        v_failed AS failed_tests,
        ROUND(
            100.0 * v_passed / NULLIF(v_total, 0),
            2
        ) AS success_percentage,
        IF(
            v_total = 6 AND v_failed = 0,
            'ALL TESTS PASSED',
            'TEST FAILURE'
        ) AS final_status;


    DROP TEMPORARY TABLE tx_results;

    -- Fail explicitly if any test did not pass

    IF v_total <> 6 OR v_failed <> 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Single transaction test suite failed';

    END IF;

END$$

DELIMITER ;


-- Execute automated test suite

CALL sp_test_single_transaction();


-- Remove temporary test runner

DROP PROCEDURE sp_test_single_transaction;
