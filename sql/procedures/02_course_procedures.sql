
-- =====================================================
-- SCMS: Course Stored Procedures
-- =====================================================

USE scms_db;

DROP PROCEDURE IF EXISTS sp_get_course_enrollment;

DELIMITER $$

CREATE PROCEDURE sp_get_course_enrollment(
    IN p_course_id BIGINT
)
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    -- NULL means retrieve all courses.

    IF p_course_id IS NOT NULL THEN

        IF p_course_id <= 0 THEN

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

    END IF;

    SELECT
        c.course_id,
        c.course_name,
        c.course_code,
        c.course_duration,

        COUNT(s.student_id) AS total_students,

        SUM(
            CASE
                WHEN u.is_active = TRUE THEN 1
                ELSE 0
            END
        ) AS active_students,

        SUM(
            CASE
                WHEN u.is_active = FALSE THEN 1
                ELSE 0
            END
        ) AS inactive_students

    FROM courses AS c

    LEFT JOIN students AS s
        ON c.course_id = s.course_id

    LEFT JOIN users AS u
        ON s.user_id = u.user_id

    WHERE p_course_id IS NULL
       OR c.course_id = p_course_id

    GROUP BY
        c.course_id,
        c.course_name,
        c.course_code,
        c.course_duration

    ORDER BY
        total_students DESC,
        c.course_name,
        c.course_id;

END$$

sDELIMITER ;
