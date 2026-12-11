
-- =====================================================
-- SCMS: Dashboard Stored Procedures
-- Reporting timezone: UTC
-- =====================================================

USE scms_db;

DROP PROCEDURE IF EXISTS sp_get_dashboard_stats;

DELIMITER $$

CREATE PROCEDURE sp_get_dashboard_stats()
READS SQL DATA
SQL SECURITY INVOKER
BEGIN

    WITH student_stats AS (

        SELECT
            COUNT(s.student_id) AS total_students,

            COALESCE(
                SUM(u.is_active = TRUE), 0
            ) AS active_students,

            COALESCE(
                SUM(u.is_active = FALSE), 0
            ) AS inactive_students,

            COALESCE(
                SUM(
                    s.created_at >= CAST(
                        DATE_FORMAT(
                            UTC_DATE(), '%Y-%m-01'
                        ) AS DATE
                    )
                    AND
                    s.created_at <= UTC_TIMESTAMP(6)
                ), 0
            ) AS new_students_this_month

        FROM students AS s
        INNER JOIN users AS u
            ON s.user_id = u.user_id

    ),

    course_stats AS (

        SELECT
            COUNT(*) AS total_courses,

            COALESCE(
                SUM(total_students > 0), 0
            ) AS courses_with_students,

            COALESCE(
                SUM(total_students = 0), 0
            ) AS empty_courses

        FROM vw_course_enrollment

    )

    SELECT
        ss.total_students,
        ss.active_students,
        ss.inactive_students,
        ss.new_students_this_month,

        cs.total_courses,
        cs.courses_with_students,
        cs.empty_courses,

        COALESCE(
            ROUND(
                100.0 * ss.active_students
                / NULLIF(ss.total_students, 0),
                2
            ), 0
        ) AS active_student_percentage,

        COALESCE(
            ROUND(
                ss.total_students
                / NULLIF(cs.total_courses, 0),
                2
            ), 0
        ) AS average_students_per_course,

        UTC_TIMESTAMP(6) AS generated_at

    FROM student_stats AS ss
    CROSS JOIN course_stats AS cs;

END$$

DELIMITER ;
