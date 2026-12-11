
-- =====================================================
-- SCMS: Window Functions
-- =====================================================

USE scms_db;


-- Q1. Course enrollment ranking

WITH enrollment AS (
    SELECT
        c.course_id,
        c.course_name,
        COUNT(s.student_id) AS total_students
    FROM courses AS c
    LEFT JOIN students AS s
        ON c.course_id = s.course_id
    GROUP BY c.course_id, c.course_name
)

SELECT
    course_id,
    course_name,
    total_students,

    ROW_NUMBER() OVER (
        ORDER BY total_students DESC,
                 course_name,
                 course_id
    ) AS row_number_rank,

    RANK() OVER (
        ORDER BY total_students DESC
    ) AS enrollment_rank,

    DENSE_RANK() OVER (
        ORDER BY total_students DESC
    ) AS dense_enrollment_rank

FROM enrollment
ORDER BY row_number_rank;


-- Q2. Student numbering within each course

SELECT
    s.student_id,
    s.full_name,
    s.roll_number,
    c.course_name,

    ROW_NUMBER() OVER (
        PARTITION BY s.course_id
        ORDER BY s.created_at, s.student_id
    ) AS course_student_number

FROM students AS s
INNER JOIN courses AS c
    ON s.course_id = c.course_id
ORDER BY s.course_id, course_student_number;


-- Q3. Display enrollment counts alongside
-- individual student records

SELECT
    s.student_id,
    s.full_name,
    c.course_name,

    COUNT(*) OVER (
        PARTITION BY s.course_id
    ) AS students_in_course

FROM students AS s
INNER JOIN courses AS c
    ON s.course_id = c.course_id
ORDER BY c.course_name, s.student_id;


-- Q4. Monthly registrations and cumulative totals

WITH monthly_counts AS (
    SELECT
        DATE_FORMAT(created_at, '%Y-%m') AS month,
        COUNT(*) AS total_students
    FROM students
    WHERE created_at <= UTC_TIMESTAMP(6)
    GROUP BY DATE_FORMAT(created_at, '%Y-%m')
)

SELECT
    month,
    total_students,

    SUM(total_students) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS cumulative_registrations

FROM monthly_counts
ORDER BY month;


-- Q5. Monthly registration growth
-- Zero-filled calendar months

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

monthly_counts AS (
    SELECT
        ms.month_start,
        COUNT(s.student_id) AS total_students
    FROM month_series AS ms
    LEFT JOIN students AS s
        ON s.created_at >= ms.month_start
        AND s.created_at < DATE_ADD(
            ms.month_start, INTERVAL 1 MONTH
        )
        AND s.created_at <= UTC_TIMESTAMP(6)
    GROUP BY ms.month_start
),

growth_data AS (
    SELECT
        month_start,
        total_students,

        LAG(total_students) OVER (
            ORDER BY month_start
        ) AS previous_month_students

    FROM monthly_counts
)

SELECT
    DATE_FORMAT(month_start, '%Y-%m') AS month,
    total_students,
    previous_month_students,

    total_students - previous_month_students
        AS registration_change,

    ROUND(
        100.0 *
        (total_students - previous_month_students)
        / NULLIF(previous_month_students, 0),
        2
    ) AS growth_percentage

FROM growth_data
ORDER BY month_start;


-- Q6. Enrollment percentage using a window function

WITH enrollment AS (
    SELECT
        c.course_id,
        c.course_name,
        COUNT(s.student_id) AS total_students
    FROM courses AS c
    LEFT JOIN students AS s
        ON c.course_id = s.course_id
    GROUP BY c.course_id, c.course_name
)

SELECT
    course_id,
    course_name,
    total_students,

    COALESCE(
        ROUND(
            100.0 * total_students
            / NULLIF(
                SUM(total_students) OVER (), 0
            ),
            2
        ), 0
    ) AS enrollment_percentage

FROM enrollment
ORDER BY total_students DESC, course_id;
