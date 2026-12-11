
-- =====================================================
-- Project: Student and Course Management System
-- Module: Automated Bulk Transaction Tests
-- Database: scms_transaction_test
-- Total test cases: 7
-- =====================================================

USE scms_transaction_test;

DROP PROCEDURE IF EXISTS sp_test_bulk_transaction;

DELIMITER $$

CREATE PROCEDURE sp_test_bulk_transaction()
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN

    -- Student state variables

    DECLARE v_student1_course BIGINT;
    DECLARE v_student2_course BIGINT;
    DECLARE v_student3_course BIGINT;

    -- Audit variables

    DECLARE v_audit_before BIGINT;
    DECLARE v_audit_after BIGINT;
    DECLARE v_last_audit_id BIGINT;
    DECLARE v_matching_audits BIGINT;

    -- Exception variables

    DECLARE v_error_received BOOLEAN DEFAULT FALSE;
    DECLARE v_error_message VARCHAR(255);

    -- Timestamp variables

    DECLARE v_student1_time_before DATETIME(6);
    DECLARE v_student2_time_before DATETIME(6);

    DECLARE v_student1_time_after DATETIME(6);
    DECLARE v_student2_time_after DATETIME(6);

    -- Test summary variables

    DECLARE v_total INT;
    DECLARE v_passed INT;
    DECLARE v_failed INT;


    -- Handle unexpected SQL exceptions

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        DROP TEMPORARY TABLE IF EXISTS bulk_results;
        RESIGNAL;
    END;


    -- Create temporary test result table

    DROP TEMPORARY TABLE IF EXISTS bulk_results;

    CREATE TEMPORARY TABLE bulk_results (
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


    SELECT COUNT(*)
    INTO v_audit_before
    FROM audit_logs;

    SELECT COALESCE(MAX(audit_id), 0)
    INTO v_last_audit_id
    FROM audit_logs;


    -- =================================================
    -- BTX-01: Successful bulk reassignment
    -- =================================================

    CALL sp_bulk_reassign_students(
        JSON_ARRAY(1, 2),
        3,
        1
    );

    SELECT course_id
    INTO v_student1_course
    FROM students
    WHERE student_id = 1;

    SELECT course_id
    INTO v_student2_course
    FROM students
    WHERE student_id = 2;

    SELECT course_id
    INTO v_student3_course
    FROM students
    WHERE student_id = 3;

    INSERT INTO bulk_results
    VALUES (
        'BTX-01',
        'Successful bulk student reassignment',
        IF(
            v_student1_course = 3
            AND v_student2_course = 3
            AND v_student3_course = 2,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Student 1: ', v_student1_course,
            '; Student 2: ', v_student2_course,
            '; Student 3: ', v_student3_course
        )
    );


    -- =================================================
    -- BTX-02: Bulk audit consistency
    -- =================================================

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    SELECT COUNT(*)
    INTO v_matching_audits
    FROM audit_logs
    WHERE audit_id > v_last_audit_id
      AND actor_id_snapshot = 1
      AND action = 'BULK_REASSIGN'
      AND resource_type = 'STUDENT'
      AND resource_id IS NULL
      AND JSON_EXTRACT(
          metadata, '$.course_id'
      ) = 3
      AND JSON_EXTRACT(
          metadata, '$.requested_count'
      ) = 2
      AND JSON_EXTRACT(
          metadata, '$.updated_count'
      ) = 2
      AND JSON_EXTRACT(
          metadata, '$.unchanged_count'
      ) = 0
      AND JSON_LENGTH(
          metadata, '$.student_ids'
      ) = 2
      AND JSON_CONTAINS(
          JSON_EXTRACT(metadata, '$.student_ids'),
          JSON_ARRAY(1, 2)
      ) = 1;

    INSERT INTO bulk_results
    VALUES (
        'BTX-02',
        'Bulk operation audit consistency',
        IF(
            v_audit_after = v_audit_before + 1
            AND v_matching_audits = 1,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'New audits: ',
            v_audit_after - v_audit_before,
            '; Matching audits: ',
            v_matching_audits
        )
    );


    -- Capture successful committed state

    SET v_audit_before = v_audit_after;

    SELECT updated_at
    INTO v_student1_time_before
    FROM students
    WHERE student_id = 1;

    SELECT updated_at
    INTO v_student2_time_before
    FROM students
    WHERE student_id = 2;


    -- =================================================
    -- BTX-03: Nonexistent student rejection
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

        CALL sp_bulk_reassign_students(
            JSON_ARRAY(1, 999999),
            2,
            1
        );

    END;

    INSERT INTO bulk_results
    VALUES (
        'BTX-03',
        'Nonexistent student ID rejected',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'One or more student accounts are invalid',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- BTX-04: Atomic state preservation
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

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    INSERT INTO bulk_results
    VALUES (
        'BTX-04',
        'Invalid bulk request preserves state',
        IF(
            v_student1_course = 3
            AND v_student2_course = 3
            AND v_student1_time_after =
                v_student1_time_before
            AND v_student2_time_after =
                v_student2_time_before
            AND v_audit_after = v_audit_before,
            'PASS', 'FAIL'
        ),
        CONCAT(
            'Student 1: ', v_student1_course,
            '; Student 2: ', v_student2_course,
            '; Audit difference: ',
            v_audit_after - v_audit_before
        )
    );


    -- =================================================
    -- BTX-05: Duplicate student ID rejection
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

        CALL sp_bulk_reassign_students(
            JSON_ARRAY(1, 1),
            2,
            1
        );

    END;

    INSERT INTO bulk_results
    VALUES (
        'BTX-05',
        'Duplicate student IDs rejected',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Duplicate student IDs are not allowed',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- BTX-06: Empty student array rejection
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

        CALL sp_bulk_reassign_students(
            JSON_ARRAY(),
            2,
            1
        );

    END;

    INSERT INTO bulk_results
    VALUES (
        'BTX-06',
        'Empty student array rejected',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Provide between 1 and 100 student IDs',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- BTX-07: Negative student ID rejection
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

        CALL sp_bulk_reassign_students(
            JSON_ARRAY(-1),
            2,
            1
        );

    END;

    INSERT INTO bulk_results
    VALUES (
        'BTX-07',
        'Negative student ID rejected',
        IF(
            v_error_received = TRUE
            AND v_error_message =
                'Student IDs must be positive integers',
            'PASS', 'FAIL'
        ),
        COALESCE(
            v_error_message,
            'Expected exception was not raised'
        )
    );


    -- =================================================
    -- Final state verification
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

    SELECT COUNT(*)
    INTO v_audit_after
    FROM audit_logs;

    IF NOT (
        v_student1_course = 3
        AND v_student2_course = 3
        AND v_student3_course = 2
        AND v_student1_time_after =
            v_student1_time_before
        AND v_student2_time_after =
            v_student2_time_before
        AND v_audit_after = v_audit_before
    ) THEN

        UPDATE bulk_results
        SET result = 'FAIL',
            details = 'Final database state is inconsistent'
        WHERE test_id = 'BTX-04';

    END IF;


    -- =================================================
    -- Display individual test results
    -- =================================================

    SELECT
        test_id,
        test_name,
        result,
        details
    FROM bulk_results
    ORDER BY test_id;


    -- =================================================
    -- Generate test summary
    -- =================================================

    SELECT COUNT(*)
    INTO v_total
    FROM bulk_results;

    SELECT COUNT(*)
    INTO v_passed
    FROM bulk_results
    WHERE result = 'PASS';

    SELECT COUNT(*)
    INTO v_failed
    FROM bulk_results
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


    -- Remove temporary result table

    DROP TEMPORARY TABLE bulk_results;


    -- Explicit failure reporting

    IF v_total <> 7 OR v_failed <> 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Bulk transaction test suite failed';

    END IF;

END$$

DELIMITER ;


-- Execute automated bulk transaction tests

CALL sp_test_bulk_transaction();


-- Remove temporary test runner

DROP PROCEDURE sp_test_bulk_transaction;
