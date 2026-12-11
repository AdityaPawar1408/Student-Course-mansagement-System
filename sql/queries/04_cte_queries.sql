
-- =====================================================
-- SCMS: Common Table Expressions
-- =====================================================

USE scms_db;


-- Q1. Course enrollment using a CTE

WITH course_enrollment AS (
    SELECT
        c.course_id,
        c.course_name,
        COUNT(s.student_id) AS total_students
    FROM courses AS c
    LEFT JOIN students AS s
        ON c.course_id = s.course_id
    GROUP BY c.course_id, c.course_name
)

SELECT *
FROM course_enrollment
ORDER BY total_students DESC, course_id;


-- Q2. Above-average enrollment using multiple CTEs

WITH course_enrollment AS (
    SELECT
        c.course_id,
        c.course_name,
        COUNT(s.student_id) AS total_students
    FROM courses AS c
    LEFT JOIN students AS s
        ON c.course_id = s.course_id
    GROUP BY c.course_id, c.course_name
),

average_enrollment AS (
    SELECT
        AVG(total_students) AS average_students
    FROM course_enrollment
)

SELECT
    ce.course_id,
    ce.course_name,
    ce.total_students,
    ROUND(ae.average_students, 2) AS average_students
FROM course_enrollment AS ce
CROSS JOIN average_enrollment AS ae
WHERE ce.total_students > ae.average_students
ORDER BY ce.total_students DESC;


-- Q3. Student account statistics using a CTE

WITH student_status AS (
    SELECT
        s.student_id,
        s.course_id,
        u.is_active
    FROM students AS s
    INNER JOIN users AS u
        ON s.user_id = u.user_id
)

SELECT
    COUNT(*) AS total_students,
    COALESCE(SUM(is_active = TRUE), 0)
        AS active_students,
    COALESCE(SUM(is_active = FALSE), 0)
        AS inactive_students
FROM student_status;


-- Q4. Recursive CTE for six calendar months
-- Includes months with zero registrations

WITH RECURSIVE month_series AS (

    SELECT DATE_SUB(
        CAST(
            DATE_FORMAT(UTC_DATE(), '%Y-%m-01')
            AS DATE
        ),
        INTERVAL 5 MONTH
    ) AS month_start

    UNION ALL

    SELECT DATE_ADD(month_start, INTERVAL 1 MONTH)
    FROM month_series
    WHERE month_start < CAST(
        DATE_FORMAT(UTC_DATE(), '%Y-%m-01')
        AS DATE
    )
),

monthly_registrations AS (
    SELECT
        DATE_FORMAT(created_at, '%Y-%m') AS month_key,
        COUNT(*) AS total_students
    FROM students
    WHERE created_at >= (
        SELECT MIN(month_start)
        FROM month_series
    )
    AND created_at <= UTC_TIMESTAMP(6)
    GROUP BY DATE_FORMAT(created_at, '%Y-%m')
)

SELECT
    DATE_FORMAT(ms.month_start, '%Y-%m') AS month,
    DATE_FORMAT(ms.month_start, '%b %Y') AS month_label,
    COALESCE(mr.total_students, 0) AS total_students
FROM month_series AS ms
LEFT JOIN monthly_registrations AS mr
    ON DATE_FORMAT(ms.month_start, '%Y-%m')
        = mr.month_key
ORDER BY ms.month_start;


-- Q5. Course enrollment percentage

WITH course_counts AS (
    SELECT
        c.course_id,
        c.course_name,
        COUNT(s.student_id) AS total_students
    FROM courses AS c
    LEFT JOIN students AS s
        ON c.course_id = s.course_id
    GROUP BY c.course_id, c.course_name
),

overall_count AS (
    SELECT SUM(total_students) AS all_students
    FROM course_counts
)

SELECT
    cc.course_id,
    cc.course_name,
    cc.total_students,
    COALESCE(
        ROUND(
            100.0 * cc.total_students
            / NULLIF(oc.all_students, 0),
            2
        ), 0
    ) AS enrollment_percentage
FROM course_counts AS cc
CROSS JOIN overall_count AS oc
ORDER BY enrollment_percentage DESC, cc.course_id;
