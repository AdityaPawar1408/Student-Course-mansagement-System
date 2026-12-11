
-- =====================================================
-- SCMS: Student Management Queries
-- =====================================================

USE scms_db;


-- Q1. Retrieve all students with account and course details

SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    u.email,
    s.phone,
    u.is_active,
    c.course_name,
    c.course_code,
    c.course_duration,
    s.created_at
FROM students AS s
INNER JOIN users AS u
    ON s.user_id = u.user_id
INNER JOIN courses AS c
    ON s.course_id = c.course_id
ORDER BY s.full_name, s.student_id;


-- Q2. Retrieve students enrolled in a specific course

SET @course_code = 'PY101';

SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    c.course_name
FROM students AS s
INNER JOIN courses AS c
    ON s.course_id = c.course_id
WHERE c.course_code = @course_code
ORDER BY s.full_name;


-- Q3. Retrieve active students

SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    c.course_name
FROM students AS s
INNER JOIN users AS u
    ON s.user_id = u.user_id
INNER JOIN courses AS c
    ON s.course_id = c.course_id
WHERE u.is_active = TRUE;


-- Q4. Retrieve inactive students

SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    c.course_name
FROM students AS s
INNER JOIN users AS u
    ON s.user_id = u.user_id
INNER JOIN courses AS c
    ON s.course_id = c.course_id
WHERE u.is_active = FALSE;


-- Q5. Search students by name or roll number

SET @search_term = 'Rahul';

SELECT
    student_id,
    roll_number,
    full_name
FROM students
WHERE full_name LIKE CONCAT('%', @search_term, '%')
   OR roll_number LIKE CONCAT('%', @search_term, '%')
ORDER BY full_name;


-- Q6. Classify student account status using CASE

SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    CASE
        WHEN u.is_active = TRUE THEN 'Active'
        ELSE 'Inactive'
    END AS account_status
FROM students AS s
INNER JOIN users AS u
    ON s.user_id = u.user_id;


-- Q7. Retrieve recently registered students

SELECT
    student_id,
    roll_number,
    full_name,
    created_at
FROM students
WHERE created_at >=
    UTC_TIMESTAMP() - INTERVAL 30 DAY
AND created_at <= UTC_TIMESTAMP()
ORDER BY created_at DESC, student_id DESC;


-- Q8. Paginated student retrieval

SELECT
    s.student_id,
    s.roll_number,
    s.full_name,
    c.course_name
FROM students AS s
INNER JOIN courses AS c
    ON s.course_id = c.course_id
ORDER BY s.student_id
LIMIT 10 OFFSET 0;


-- Q9. Retrieve student accounts without profiles

SELECT
    u.user_id,
    u.email,
    u.is_active
FROM users AS u
WHERE u.role = 'STUDENT'
AND NOT EXISTS (
    SELECT 1
    FROM students AS s
    WHERE s.user_id = u.user_id
);


-- Q10. Retrieve students enrolled in courses
-- longer than the average course duration

SELECT
    s.student_id,
    s.full_name,
    c.course_name,
    c.course_duration
FROM students AS s
INNER JOIN courses AS c
    ON s.course_id = c.course_id
WHERE c.course_duration > (
    SELECT AVG(course_duration)
    FROM courses
);
