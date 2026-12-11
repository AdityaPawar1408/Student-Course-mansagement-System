
-- =====================================================
-- SCMS: Query Optimization and Execution Plans
-- =====================================================

USE scms_db;


-- Q1. Indexed student lookup

EXPLAIN
SELECT
    student_id,
    full_name,
    roll_number
FROM students
WHERE roll_number = 'STU001';


-- Q2. Indexed course lookup

EXPLAIN
SELECT
    course_id,
    course_name
FROM courses
WHERE course_code = 'PY101';


-- Q3. Course-wise student retrieval

EXPLAIN
SELECT
    s.student_id,
    s.full_name,
    c.course_name
FROM students AS s
INNER JOIN courses AS c
    ON s.course_id = c.course_id
WHERE c.course_code = 'PY101';


-- Q4. Non-sargable date filtering
-- Function applied directly to indexed column

EXPLAIN
SELECT
    student_id,
    created_at
FROM students
WHERE DATE(created_at) = UTC_DATE();


-- Q5. Sargable date filtering
-- Equivalent date-range query

EXPLAIN
SELECT
    student_id,
    created_at
FROM students
WHERE created_at >= UTC_DATE()
AND created_at < UTC_DATE() + INTERVAL 1 DAY;


-- Q6. Prefix search

EXPLAIN
SELECT
    student_id,
    full_name
FROM students
WHERE full_name LIKE 'Rah%';


-- Q7. Leading-wildcard search

EXPLAIN
SELECT
    student_id,
    full_name
FROM students
WHERE full_name LIKE '%Rah%';


-- Q8. Course enrollment view execution plan

EXPLAIN
SELECT *
FROM vw_course_enrollment
ORDER BY total_students DESC;


-- Q9. Recent audit activity

EXPLAIN
SELECT
    audit_id,
    action,
    resource_type,
    created_at
FROM audit_logs
ORDER BY created_at DESC, audit_id DESC
LIMIT 10;


-- Q10. Actual execution statistics
-- EXPLAIN ANALYZE executes the SELECT statement

EXPLAIN ANALYZE
SELECT
    student_id,
    full_name,
    roll_number
FROM students
WHERE roll_number = 'STU001';
