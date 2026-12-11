
-- =====================================================
-- SCMS: Stored Procedure Validation Tests
-- No successful student modifications are performed.
-- =====================================================

USE scms_db;

DROP PROCEDURE IF EXISTS sp_test_validation;

DELIMITER $$

CREATE PROCEDURE sp_test_validation()
SQL SECURITY INVOKER
BEGIN

    DECLARE v_error BOOLEAN DEFAULT FALSE;
    DECLARE v_valid BOOLEAN DEFAULT FALSE;
    DECLARE v_message VARCHAR(255);

    DROP TEMPORARY TABLE IF EXISTS
        procedure_test_results;

    CREATE TEMPORARY TABLE procedure_test_results (
        test_id INT AUTO_INCREMENT PRIMARY KEY,
        test_name VARCHAR(150),
        result VARCHAR(10)
    );


    -- Test 1: Invalid student ID

    SET v_error = FALSE;

    BEGIN

        DECLARE CONTINUE HANDLER
            FOR SQLSTATE '45000'
            SET v_error = TRUE;

        CALL sp_get_student_by_id(-1);

    END;

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject invalid student ID',
        IF(v_error, 'PASS', 'FAIL')
    );


    -- Test 2: NULL student ID

    SET v_error = FALSE;

    BEGIN

        DECLARE CONTINUE HANDLER
            FOR SQLSTATE '45000'
            SET v_error = TRUE;

        CALL sp_get_student_by_id(NULL);

    END;

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject NULL student ID',
        IF(v_error, 'PASS', 'FAIL')
    );


    -- Test 3: Invalid course ID

    SET v_error = FALSE;

    BEGIN

        DECLARE CONTINUE HANDLER
            FOR SQLSTATE '45000'
            SET v_error = TRUE;

        CALL sp_get_students_by_course(-1);

    END;

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject invalid course ID',
        IF(v_error, 'PASS', 'FAIL')
    );


    -- Test 4: Invalid pagination limit

    SET v_error = FALSE;

    BEGIN

        DECLARE CONTINUE HANDLER
            FOR SQLSTATE '45000'
            SET v_error = TRUE;

        CALL sp_search_students('', 101, 0);

    END;

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject pagination limit above 100',
        IF(v_error, 'PASS', 'FAIL')
    );


    -- Test 5: Invalid pagination offset

    SET v_error = FALSE;

    BEGIN

        DECLARE CONTINUE HANDLER
            FOR SQLSTATE '45000'
            SET v_error = TRUE;

        CALL sp_search_students('', 10, -1);

    END;

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject negative pagination offset',
        IF(v_error, 'PASS', 'FAIL')
    );


    -- Test 6: Invalid enrollment course

    SET v_error = FALSE;

    BEGIN

        DECLARE CONTINUE HANDLER
            FOR SQLSTATE '45000'
            SET v_error = TRUE;

        CALL sp_get_course_enrollment(-1);

    END;

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject invalid enrollment course ID',
        IF(v_error, 'PASS', 'FAIL')
    );


    -- Test 7: Invalid registration email

    CALL sp_validate_student_registration(
        'invalid-email',
        'SQLTEST001',
        'SQL Test Student',
        1,
        v_valid,
        v_message
    );

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject invalid registration email',
        IF(
            v_valid = FALSE
            AND v_message = 'Invalid email address',
            'PASS',
            'FAIL'
        )
    );


    -- Test 8: Missing roll number

    CALL sp_validate_student_registration(
        'sql-test@example.com',
        '',
        'SQL Test Student',
        1,
        v_valid,
        v_message
    );

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject missing roll number',
        IF(
            v_valid = FALSE
            AND v_message = 'Roll number is required',
            'PASS',
            'FAIL'
        )
    );


    -- Test 9: Missing full name

    CALL sp_validate_student_registration(
        'sql-test@example.com',
        'SQLTEST001',
        '',
        1,
        v_valid,
        v_message
    );

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject missing student name',
        IF(
            v_valid = FALSE
            AND v_message = 'Full name is required',
            'PASS',
            'FAIL'
        )
    );


    -- Test 10: Invalid registration course

    CALL sp_validate_student_registration(
        'sql-test@example.com',
        'SQLTEST001',
        'SQL Test Student',
        -1,
        v_valid,
        v_message
    );

    INSERT INTO procedure_test_results
        (test_name, result)
    VALUES (
        'Reject invalid registration course',
        IF(
            v_valid = FALSE
            AND v_message = 'Invalid course ID',
            'PASS',
            'FAIL'
        )
    );


    -- Display individual test results

    SELECT *
    FROM procedure_test_results
    ORDER BY test_id;


    -- Display test summary

    SELECT
        COUNT(*) AS total_tests,
        SUM(result = 'PASS') AS passed_tests,
        SUM(result = 'FAIL') AS failed_tests
    FROM procedure_test_results;

    DROP TEMPORARY TABLE procedure_test_results;

END$$

DELIMITER ;


-- Execute tests

CALL sp_test_validation();


-- Remove temporary test runner

DROP PROCEDURE sp_test_validation;
