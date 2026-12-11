
-- =====================================================
-- SCMS: Reusable Database Views
-- =====================================================

USE scms_db;


-- View 1: Student and course details

CREATE OR REPLACE
SQL SECURITY INVOKER
VIEW vw_student_details AS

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
    ON s.course_id = c.course_id;


-- View 2: Course-wise enrollment

CREATE OR REPLACE
SQL SECURITY INVOKER
VIEW vw_course_enrollment AS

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

GROUP BY
    c.course_id,
    c.course_name,
    c.course_code,
    c.course_duration;


-- View 3: Active student records

CREATE OR REPLACE
SQL SECURITY INVOKER
VIEW vw_active_students AS

SELECT
    student_id,
    roll_number,
    full_name,
    course_id,
    course_name,
    course_code,
    created_at
FROM vw_student_details
WHERE is_active = TRUE;


-- View 4: Monthly registrations

CREATE OR REPLACE
SQL SECURITY INVOKER
VIEW vw_monthly_registrations AS

SELECT
    DATE_FORMAT(created_at, '%Y-%m') AS month,
    COUNT(*) AS total_students
FROM students
WHERE created_at <= UTC_TIMESTAMP(6)
GROUP BY DATE_FORMAT(created_at, '%Y-%m');


-- View 5: Administrative activity summary

CREATE OR REPLACE
SQL SECURITY INVOKER
VIEW vw_audit_summary AS

SELECT
    action,
    resource_type,
    COUNT(*) AS total_operations
FROM audit_logs
GROUP BY action, resource_type;
