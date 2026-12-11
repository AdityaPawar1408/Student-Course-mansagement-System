
-- =====================================================
-- SCMS: Isolated Transaction Test Fixtures
-- =====================================================

USE scms_transaction_test;

DROP PROCEDURE IF EXISTS sp_seed_transaction_fixtures;

DELIMITER $$

CREATE PROCEDURE sp_seed_transaction_fixtures()
SQL SECURITY INVOKER
BEGIN

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Ensure the test tables are empty

    IF EXISTS (SELECT 1 FROM users)
       OR EXISTS (SELECT 1 FROM courses)
       OR EXISTS (SELECT 1 FROM students)
       OR EXISTS (SELECT 1 FROM audit_logs) THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Test database is not empty';

    END IF;

    -- Insert fictional courses

    INSERT INTO courses (
        course_id,
        course_name,
        course_code,
        course_duration,
        created_at,
        updated_at
    )
    VALUES
        (1, 'Python Programming', 'TXPY101', 3,
         UTC_TIMESTAMP(6), UTC_TIMESTAMP(6)),

        (2, 'Data Science', 'TXDS101', 6,
         UTC_TIMESTAMP(6), UTC_TIMESTAMP(6)),

        (3, 'Artificial Intelligence', 'TXAI101', 6,
         UTC_TIMESTAMP(6), UTC_TIMESTAMP(6));

    -- Insert fictional user accounts
    -- Passwords are intentionally unusable.

    INSERT INTO users (
        user_id,
        email,
        password,
        role,
        is_active,
        is_staff,
        is_superuser,
        date_joined,
        last_login
    )
    VALUES
        (1, 'tx-admin@example.com', '!sql-test',
         'ADMIN', TRUE, TRUE, FALSE,
         UTC_TIMESTAMP(6), NULL),

        (2, 'tx-student1@example.com', '!sql-test',
         'STUDENT', TRUE, FALSE, FALSE,
         UTC_TIMESTAMP(6), NULL),

        (3, 'tx-student2@example.com', '!sql-test',
         'STUDENT', TRUE, FALSE, FALSE,
         UTC_TIMESTAMP(6), NULL),

        (4, 'tx-student3@example.com', '!sql-test',
         'STUDENT', TRUE, FALSE, FALSE,
         UTC_TIMESTAMP(6), NULL);

    -- Insert student profiles

    INSERT INTO students (
        student_id,
        user_id,
        course_id,
        roll_number,
        full_name,
        phone,
        created_at,
        updated_at
    )
    VALUES
        (1, 2, 1, 'TX001', 'Test Student One', '',
         UTC_TIMESTAMP(6), UTC_TIMESTAMP(6)),

        (2, 3, 1, 'TX002', 'Test Student Two', '',
         UTC_TIMESTAMP(6), UTC_TIMESTAMP(6)),

        (3, 4, 2, 'TX003', 'Test Student Three', '',
         UTC_TIMESTAMP(6), UTC_TIMESTAMP(6));

    COMMIT;

END$$

DELIMITER ;

CALL sp_seed_transaction_fixtures();

DROP PROCEDURE sp_seed_transaction_fixtures;
