
-- =====================================================
-- SCMS: Dashboard Analytics Queries
-- Reporting timestamps: UTC
-- =====================================================

USE scms_db;


-- Q1. Consolidated student statistics

SELECT
    COUNT(s.student_id) AS total_students,

    COALESCE(
        SUM(CASE
            WHEN u.is_active = TRUE THEN 1
            ELSE 0
        END), 0
    ) AS active_students,

    COALESCE(
        SUM(CASE
            WHEN u.is_active = FALSE THEN 1
            ELSE 0
        END), 0
    ) AS inactive_students,

    COALESCE(
        ROUND(
            100.0 * SUM(
                CASE
                    WHEN u.is_active = TRUE THEN 1
                    ELSE 0
                END
            ) / NULLIF(COUNT(s.student_id), 0),
            2
        ), 0
    ) AS active_student_percentage

FROM students AS s
INNER JOIN users AS u
    ON s.user_id = u.user_id;


-- Q2. Consolidated course statistics

SELECT
    COUNT(DISTINCT c.course_id) AS total_courses,

    COUNT(DISTINCT CASE
        WHEN s.student_id IS NOT NULL
        THEN c.course_id
    END) AS courses_with_students,

    COUNT(DISTINCT CASE
        WHEN s.student_id IS NULL
        THEN c.course_id
    END) AS empty_courses

FROM courses AS c
LEFT JOIN students AS s
    ON c.course_id = s.course_id;


-- Q3. Average students per course

SELECT
    COALESCE(
        ROUND(
            (SELECT COUNT(*) FROM students)
            /
            NULLIF(
                (SELECT COUNT(*) FROM courses), 0
            ),
            2
        ), 0
    ) AS average_students_per_course;


-- Q4. Current-month student registrations

SELECT
    COUNT(*) AS new_students_this_month
FROM students
WHERE created_at >=
    CAST(
        DATE_FORMAT(UTC_DATE(), '%Y-%m-01')
        AS DATE
    )
AND created_at <= UTC_TIMESTAMP(6);


-- Q5. Monthly registrations for the last six
-- calendar months, including the current month

SELECT
    DATE_FORMAT(created_at, '%Y-%m') AS month,
    COUNT(*) AS total_students
FROM students
WHERE created_at >= DATE_SUB(
    CAST(
        DATE_FORMAT(UTC_DATE(), '%Y-%m-01')
        AS DATE
    ),
    INTERVAL 5 MONTH
)
AND created_at <= UTC_TIMESTAMP(6)
GROUP BY DATE_FORMAT(created_at, '%Y-%m')
ORDER BY month;


-- Q6. Top five popular courses

SELECT
    c.course_id,
    c.course_name,
    c.course_code,
    COUNT(s.student_id) AS total_students
FROM courses AS c
INNER JOIN students AS s
    ON c.course_id = s.course_id
GROUP BY
    c.course_id,
    c.course_name,
    c.course_code
ORDER BY
    total_students DESC,
    c.course_name,
    c.course_id
LIMIT 5;


-- Q7. Latest administrative operations

SELECT
    audit_id,
    actor_id_snapshot,
    action,
    resource_type,
    resource_id,
    created_at
FROM audit_logs
ORDER BY created_at DESC, audit_id DESC
LIMIT 10;


-- Q8. Audit activity summary by operation

SELECT
    action,
    COUNT(*) AS total_operations
FROM audit_logs
GROUP BY action
ORDER BY total_operations DESC, action;


-- Q9. Administrative activity by resource type

SELECT
    resource_type,
    COUNT(*) AS total_operations
FROM audit_logs
GROUP BY resource_type
ORDER BY total_operations DESC, resource_type;


-- Q10. Daily administrative activity

SELECT
    DATE(created_at) AS activity_date,
    COUNT(*) AS total_operations
FROM audit_logs
WHERE created_at >= UTC_DATE() - INTERVAL 29 DAY
AND created_at <= UTC_TIMESTAMP(6)
GROUP BY DATE(created_at)
ORDER BY activity_date;
