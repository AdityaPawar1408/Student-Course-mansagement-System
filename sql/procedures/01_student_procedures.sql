
-- =====================================================
-- SCMS: Student Stored Procedures
-- =====================================================

USE scms_db;

DROP PROCEDURE IF EXISTS sp_get_all_students;
DROP PROCEDURE IF EXISTS sp_get_student_by_id;
DROP PROCEDURE IF EXISTS sp_get_students_by_course;
DROP PROCEDURE IF EXISTS sp_search_students;

DELIMITER $$


-- Procedure 1: Retrieve all students

CREATE PROCEDURE sp_get_all_students()
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    SELECT
        s.student_id,
        s.roll_number,
        s.full_name,
        u.is_active,
        c.course_id,
        c.course_name,
        c.course_code,
        c.course_duration,
        s.created_at,
        s.updated_at
    FROM students AS s
    INNER JOIN users AS u
        ON s.user_id = u.user_id
    INNER JOIN courses AS c
        ON s.course_id = c.course_id
    ORDER BY s.full_name, s.student_id;

END$$


-- Procedure 2: Retrieve student by ID

CREATE PROCEDURE sp_get_student_by_id(
    IN p_student_id BIGINT
)
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    IF p_student_id IS NULL
       OR p_student_id <= 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid student ID';

    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM students
        WHERE student_id = p_student_id
    ) THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Student not found';

    END IF;

    SELECT
        s.student_id,
        s.roll_number,
        s.full_name,
        u.is_active,
        c.course_id,
        c.course_name,
        c.course_code,
        c.course_duration,
        s.created_at
    FROM students AS s
    INNER JOIN users AS u
        ON s.user_id = u.user_id
    INNER JOIN courses AS c
        ON s.course_id = c.course_id
    WHERE s.student_id = p_student_id;

END$$


-- Procedure 3: Retrieve course-wise students

CREATE PROCEDURE sp_get_students_by_course(
    IN p_course_id BIGINT
)
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    IF p_course_id IS NULL
       OR p_course_id <= 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid course ID';

    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM courses
        WHERE course_id = p_course_id
    ) THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Course not found';

    END IF;

    SELECT
        s.student_id,
        s.roll_number,
        s.full_name,
        u.is_active,
        c.course_name,
        c.course_code
    FROM students AS s
    INNER JOIN users AS u
        ON s.user_id = u.user_id
    INNER JOIN courses AS c
        ON s.course_id = c.course_id
    WHERE s.course_id = p_course_id
    ORDER BY s.full_name, s.student_id;

END$$


-- Procedure 4: Search students with pagination

CREATE PROCEDURE sp_search_students(
    IN p_search_term VARCHAR(150),
    IN p_limit INT,
    IN p_offset INT
)
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    IF p_limit IS NULL
       OR p_limit < 1
       OR p_limit > 100 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Limit must be between 1 and 100';

    END IF;

    IF p_offset IS NULL
       OR p_offset < 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Offset must be non-negative';

    END IF;

    SELECT
        s.student_id,
        s.roll_number,
        s.full_name,
        c.course_name,
        c.course_code
    FROM students AS s
    INNER JOIN courses AS c
        ON s.course_id = c.course_id
    WHERE
        p_search_term IS NULL
        OR TRIM(p_search_term) = ''
        OR s.full_name LIKE CONCAT(
            '%', TRIM(p_search_term), '%'
        )
        OR s.roll_number LIKE CONCAT(
            '%', TRIM(p_search_term), '%'
        )
    ORDER BY s.full_name, s.student_id
    LIMIT p_limit OFFSET p_offset;

END$$


DELIMITER ;
