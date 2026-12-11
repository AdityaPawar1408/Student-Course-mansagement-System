
-- =====================================================
-- SCMS: Registration Prevalidation
-- =====================================================

USE scms_db;

DROP PROCEDURE IF EXISTS
    sp_validate_student_registration;

DELIMITER $$

CREATE PROCEDURE sp_validate_student_registration(
    IN p_email VARCHAR(254),
    IN p_roll_number VARCHAR(30),
    IN p_full_name VARCHAR(150),
    IN p_course_id BIGINT,
    OUT p_is_valid BOOLEAN,
    OUT p_message VARCHAR(255)
)
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    SET p_is_valid = FALSE;

    IF p_email IS NULL
       OR TRIM(p_email) = ''
       OR p_email NOT LIKE '%_@_%._%' THEN

        SET p_message = 'Invalid email address';

    ELSEIF p_roll_number IS NULL
       OR TRIM(p_roll_number) = '' THEN

        SET p_message = 'Roll number is required';

    ELSEIF p_full_name IS NULL
       OR TRIM(p_full_name) = '' THEN

        SET p_message = 'Full name is required';

    ELSEIF p_course_id IS NULL
       OR p_course_id <= 0 THEN

        SET p_message = 'Invalid course ID';

    ELSEIF NOT EXISTS (
        SELECT 1
        FROM courses
        WHERE course_id = p_course_id
    ) THEN

        SET p_message = 'Selected course does not exist';

    ELSEIF EXISTS (
        SELECT 1
        FROM users
        WHERE email = LOWER(TRIM(p_email))
    ) THEN

        SET p_message = 'Email already exists';

    ELSEIF EXISTS (
        SELECT 1
        FROM students
        WHERE roll_number =
            UPPER(TRIM(p_roll_number))
    ) THEN

        SET p_message = 'Roll number already exists';

    ELSE

        SET p_is_valid = TRUE;
        SET p_message = 'Registration prevalidation passed';

    END IF;

END$$

DELIMITER ;
