
-- =====================================================
-- SCMS: Course Management Queries
-- =====================================================

USE scms_db;


-- Q1. Retrieve all available courses

SELECT
    course_id,
    course_name,
    course_code,
    course_duration
FROM courses
ORDER BY course_name, course_id;


-- Q2. Count students enrolled in every course

SELECT
    c.course_id,
    c.course_name,
    c.course_code,
    COUNT(s.student_id) AS total_students
FROM courses AS c
LEFT JOIN students AS s
    ON c.course_id = s.course_id
GROUP BY
    c.course_id,
    c.course_name,
    c.course_code
ORDER BY total_students DESC, c.course_name;


-- Q3. Courses without enrolled students

SELECT
    c.course_id,
    c.course_name,
    c.course_code
FROM courses AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM students AS s
    WHERE s.course_id = c.course_id
);


-- Q4. Courses with at least two students

SELECT
    c.course_id,
    c.course_name,
    COUNT(s.student_id) AS total_students
FROM courses AS c
INNER JOIN students AS s
    ON c.course_id = s.course_id
GROUP BY c.course_id, c.course_name
HAVING COUNT(s.student_id) >= 2
ORDER BY total_students DESC;


-- Q5. Active and inactive enrollment statistics

SELECT
    c.course_id,
    c.course_name,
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
GROUP BY c.course_id, c.course_name
ORDER BY total_students DESC, c.course_name;


-- Q6. Courses longer than average duration

SELECT
    course_id,
    course_name,
    course_duration
FROM courses
WHERE course_duration > (
    SELECT AVG(course_duration)
    FROM courses
)
ORDER BY course_duration DESC;


-- Q7. Course duration classification

SELECT
    course_id,
    course_name,
    course_duration,
    CASE
        WHEN course_duration <= 3 THEN 'Short-term'
        WHEN course_duration <= 6 THEN 'Medium-term'
        ELSE 'Long-term'
    END AS duration_category
FROM courses;


-- Q8. Course duration summary

SELECT
    COUNT(*) AS total_courses,
    MIN(course_duration) AS minimum_duration,
    MAX(course_duration) AS maximum_duration,
    ROUND(AVG(course_duration), 2) AS average_duration
FROM courses;


-- Q9. Courses with above-average enrollment

SELECT
    c.course_id,
    c.course_name,
    COUNT(s.student_id) AS total_students
FROM courses AS c
LEFT JOIN students AS s
    ON c.course_id = s.course_id
GROUP BY c.course_id, c.course_name
HAVING COUNT(s.student_id) > (
    SELECT
        COUNT(*) / NULLIF(
            (SELECT COUNT(*) FROM courses), 0
        )
    FROM students
)
ORDER BY total_students DESC;


-- Q10. Determine whether a course has students

SELECT
    c.course_id,
    c.course_name,
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM students AS s
            WHERE s.course_id = c.course_id
        )
        THEN 'Students enrolled'
        ELSE 'No students enrolled'
    END AS enrollment_status
FROM courses AS c;
