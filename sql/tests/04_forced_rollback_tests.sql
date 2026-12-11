
-- =====================================================
-- Project: Student and Course Management System
-- Module: Forced Failure and Automatic Rollback Tests
-- Database: scms_transaction_test
-- Total test cases: 7
--
-- WARNING:
-- Execute ONLY in the isolated transaction database.
-- Never install the fault-injection trigger in scms_db.
-- =====================================================

USE scms_transaction_test;

SET @force_audit_failure = 0;

-- Verify trigger installation before modifying data

IF NOT EXISTS (
    SELECT 1
    FROM information_schema.TRIGGERS
    WHERE TRIGGER_SCHEMA = DATABASE()
      AND TRIGGER_NAME = 'trg_tx_test_force_failure'
      AND EVENT_OBJECT_TABLE = 'audit_logs'
      AND EVENT_MANIPULATION = 'INSERT'
      AND ACTION_TIMING = 'BEFORE'
) THEN

    SIGNAL SQLSTATE '45000'
    SET MESSAGE_TEXT =
        'Fault-injection trigger is missing. Tests aborted.';

END IF;

DROP TRIGGER IF EXISTS trg_tx_test_force_failure;

DROP PROCEDURE IF EXISTS sp_test_forced_rollback;


DELIMITER $$


-- =====================================================
-- Create controlled fault-injection trigger
-- =====================================================

CREATE TRIGGER trg_tx_test_force_failure
BEFORE INSERT ON audit_logs
FOR EACH ROW
BEGIN

    IF COALESCE(@force_audit_failure, 0) = 1 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Forced audit insertion failure';

    END IF;

END$$


-- =====================================================
-- Create automated test runner
-- =====================================================

CREATE PROCEDURE sp_test_forced_rollback()
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN

    -- Student state variables

    DECLARE v_student1_course BIGINT;
    DECLARE v_student2_course BIGINT;
    DECLARE v_student3_course BIGINT;

    -- Timestamp variables

    DECLARE v_student1_time_before DATETIME(6);
    DECLARE v_student2_time_before DATETIME(6);

    DECLARE v_student1_time_after DATETIME(6);
    DECLARE v_student2_time_after DATETIME(6);

    -- Audit variables

    DECLARE v_audit_before BIGINT;
    DECLARE v_audit_after BIGINT;

    -- Exception variables

    DECLARE v_error_received BOOLEAN DEFAULT FALSE;
    DECLARE v_error_message VARCHAR(255);

    -- Test summary variables

    DECLARE v_total INT;
    DECLARE v_passed INT;
    DECLARE v_failed INT;


    -- Cleanup handler for unexpected errors

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN

        SET @force_audit_failure = 0;

        ROLLBACK;

        DROP TEMPORARY TABLE IF EXISTS
            rollback_results;

        RESIGNAL;

    END;


    -- Ensure fault injection is initially disabled

    SET @force_audit_failure = 0;


    -- Create temporary result table

    DROP TEMPORARY TABLE IF EXISTS rollback_results;

    CREATE TEMPORARY TABLE rollback_results (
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
    WHERE student_id IN (1, 2);

    COMMIT;


    -- Capture original student timestamps

    SELECT updated_at
    INTO v_student1_time_before
    FROM students
    WHERE student_id = 1;

    SELECT updated_at
    INTO v_student2_time_before
    FROM students
    WHERE student_id = 2;


    -- Capture original audit count

    SELECT COUNT(*)
    INTO v_audit_before
    FROM audit_logs;


    -- =================================================
    -- FRX-01: Forced single-operation failure
    -- =================================================

    SET v_error_received = FALSE;
    SET v_error_message = NULL;

    SET @force_audit_failure = 1;

    BEGIN

        DECLARE CONTINUE HANDLER FOR SQLSTATE '45000'
        BEGIN

            GET DIAGNOSTICS CONDITION 1
                v_error_message = MESSAGE_TEXT;

            SET v_error_received = TRUE;

        END;


        -- Student update should execute first.
        -- Audit insertion should then fail.

        CALL sp_reassign_student_course(
            1,
            2,
            1
        );

    END;

    SET @force_audit_failure = 0;


    INSERT INTO rollback_results
    VALUES (
        'FRX-01',
        'Forced single-operation failure propagated',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Forced audit insertion failure',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- FRX-02: Single student course restoration
    -- =================================================

    SELECT course_id, updated_at
    INTO v_student1_course,
         v_student1_time_after
    FROM students
    WHERE student_id = 1;

    INSERT INTO rollback_results
    VALUES (
        'FRX-02',
        'Single student course restored',
        IF(
            v_student1_course = 1,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Expected course: 1; Actual course: ',
            v_student1_course
        )
    );


    -- =================================================
    -- FRX-03: Single student timestamp restoration
    -- =================================================

    INSERT INTO rollback_results
    VALUES (
        'FRX-03',
        'Single student timestamp restored',
        IF(
            v_student1_time_after =
                v_student1_time_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Original: ', v_student1_time_before,
            '; Current: ', v_student1_time_after
        )
    );


    -- =================================================
    -- FRX-04: Single operation audit consistency
    -- =================================================

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    INSERT INTO rollback_results
    VALUES (
        'FRX-04',
        'Single operation audit count unchanged',
        IF(
            v_audit_after = v_audit_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Before: ', v_audit_before,
            '; After: ', v_audit_after
        )
    );


    -- Do not proceed to bulk testing if the
    -- single-operation rollback failed.

    IF EXISTS (
        SELECT 1
        FROM rollback_results
        WHERE result = 'FAIL'
    ) THEN

        SELECT *
        FROM rollback_results
        ORDER BY test_id;

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Single rollback checks failed';

    END IF;


    -- =================================================
    -- FRX-05: Forced bulk-operation failure
    -- =================================================

    SET v_error_received = FALSE;
    SET v_error_message = NULL;

    SET @force_audit_failure = 1;

    BEGIN

        DECLARE CONTINUE HANDLER FOR SQLSTATE '45000'
        BEGIN

            GET DIAGNOSTICS CONDITION 1
                v_error_message = MESSAGE_TEXT;

            SET v_error_received = TRUE;

        END;


        -- Both students should be updated first.
        -- Bulk audit insertion should then fail.

        CALL sp_bulk_reassign_students(
            JSON_ARRAY(1, 2),
            3,
            1
        );

    END;

    SET @force_audit_failure = 0;


    INSERT INTO rollback_results
    VALUES (
        'FRX-05',
        'Forced bulk-operation failure propagated',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Forced audit insertion failure',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- FRX-06: Bulk student state restoration
    -- =================================================

    SELECT course_id, updated_at
    INTO v_student1_course,
         v_student1_time_after
    FROM students
    WHERE student_id = 1;

    SELECT course_id, updated_at
    INTO v_student2_course,
         v_student2_time_after
    FROM students
    WHERE student_id = 2;

    SELECT course_id
    INTO v_student3_course
    FROM students
    WHERE student_id = 3;


    INSERT INTO rollback_results
    VALUES (
        'FRX-06',
        'Bulk student courses and timestamps restored',
        IF(
            v_student1_course = 1
            AND v_student2_course = 1
            AND v_student3_course = 2
            AND v_student1_time_after =
                v_student1_time_before
            AND v_student2_time_after =
                v_student2_time_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Student 1: ', v_student1_course,
            '; Student 2: ', v_student2_course,
            '; Student 3: ', v_student3_course
        )
    );


    -- =================================================
    -- FRX-07: Bulk operation audit consistency
    -- =================================================

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    INSERT INTO rollback_results
    VALUES (
        'FRX-07',
        'Bulk operation audit count unchanged',
        IF(
            v_audit_after = v_audit_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Before: ', v_audit_before,
            '; After: ', v_audit_after
        )
    );


    -- =================================================
    -- Display individual test results
    -- =====================================================

    SELECT
        test_id,
        test_name,
        result,
        details
    FROM rollback_results
    ORDER BY test_id;


    -- =================================================
    -- Generate final test summary
    -- =================================================

    SELECT COUNT(*)
    INTO v_total
    FROM rollback_results;

    SELECT COUNT(*)
    INTO v_passed
    FROM rollback_results
    WHERE result = 'PASS';

    SELECT COUNT(*)
    INTO v_failed
    FROM rollback_results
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
            v_total = 7 AND v_failed = 0,
            'ALL TESTS PASSED',
            'TEST FAILURE'
        ) AS final_status;


    -- Disable fault injection

    SET @force_audit_failure = 0;


    -- Remove temporary result table

    DROP TEMPORARY TABLE rollback_results;


    -- Explicit failure reporting

    IF v_total <> 7 OR v_failed <> 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Forced rollback test suite failed';

    END IF;

END$$

DELIMITER ;


-- =====================================================
-- Execute automated forced rollback tests
-- =====================================================

CALL sp_test_forced_rollback();


-- =====================================================
-- Mandatory cleanup
-- =====================================================

SET @force_audit_failure = 0;

DROP TRIGGER IF EXISTS trg_tx_test_force_failure;

DROP PROCEDURE IF EXISTS sp_test_forced_rollback;
