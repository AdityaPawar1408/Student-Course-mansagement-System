
-- =====================================================
-- SCMS: View Verification
-- =====================================================

USE scms_db;


-- 1. List available views

SHOW FULL TABLES
WHERE Table_type = 'VIEW';


-- 2. Inspect view metadata

SELECT
    TABLE_NAME,
    IS_UPDATABLE,
    SECURITY_TYPE
FROM information_schema.VIEWS
WHERE TABLE_SCHEMA = DATABASE()
AND TABLE_NAME IN (
    'vw_student_details',
    'vw_course_enrollment',
    'vw_active_students',
    'vw_monthly_registrations',
    'vw_audit_summary'
)
ORDER BY TABLE_NAME;


-- 3. Retrieve student details

SELECT *
FROM vw_student_details
ORDER BY full_name, student_id;


-- 4. Retrieve course enrollment

SELECT *
FROM vw_course_enrollment
ORDER BY total_students DESC, course_name;


-- 5. Retrieve active students

SELECT *
FROM vw_active_students
ORDER BY full_name, student_id;


-- 6. Retrieve monthly registrations

SELECT *
FROM vw_monthly_registrations
ORDER BY month;


-- 7. Retrieve audit summary

SELECT *
FROM vw_audit_summary
ORDER BY total_operations DESC;


-- 8. Verify student count consistency

SELECT
    (SELECT COUNT(*) FROM students)
        AS actual_students,

    (SELECT COUNT(*) FROM vw_student_details)
        AS view_students,

    CASE
        WHEN
            (SELECT COUNT(*) FROM students)
            =
            (SELECT COUNT(*) FROM vw_student_details)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result;


-- 9. Verify course count consistency

SELECT
    (SELECT COUNT(*) FROM courses)
        AS actual_courses,

    (SELECT COUNT(*) FROM vw_course_enrollment)
        AS view_courses,

    CASE
        WHEN
            (SELECT COUNT(*) FROM courses)
            =
            (SELECT COUNT(*) FROM vw_course_enrollment)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result;


-- 10. Verify total enrollment consistency

SELECT
    (SELECT COUNT(*) FROM students)
        AS actual_students,

    COALESCE(
        (SELECT SUM(total_students)
         FROM vw_course_enrollment), 0
    ) AS reported_students,

    CASE
        WHEN
            (SELECT COUNT(*) FROM students)
            =
            COALESCE(
                (SELECT SUM(total_students)
                 FROM vw_course_enrollment), 0
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result;


-- 11. Verify active student count

SELECT
    (
        SELECT COUNT(*)
        FROM students AS s
        INNER JOIN users AS u
            ON s.user_id = u.user_id
        WHERE u.is_active = TRUE
    ) AS actual_active_students,

    (
        SELECT COUNT(*)
        FROM vw_active_students
    ) AS view_active_students,

    CASE
        WHEN
            (
                SELECT COUNT(*)
                FROM students AS s
                INNER JOIN users AS u
                    ON s.user_id = u.user_id
                WHERE u.is_active = TRUE
            )
            =
            (SELECT COUNT(*) FROM vw_active_students)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result;


-- 12. Verify course enrollment calculations

SELECT
    course_id,
    course_name,
    total_students,
    active_students,
    inactive_students
FROM vw_course_enrollment
WHERE total_students <>
    active_students + inactive_students;


-- 13. Verify audit summary consistency

SELECT
    CASE
        WHEN
            (SELECT COUNT(*) FROM audit_logs)
            =
            COALESCE(
                (SELECT SUM(total_operations)
                 FROM vw_audit_summary), 0
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result;


-- 14. Verify monthly registration consistency

SELECT
    CASE
        WHEN
            (
                SELECT COUNT(*)
                FROM students
                WHERE created_at <= UTC_TIMESTAMP(6)
            )
            =
            COALESCE(
                (SELECT SUM(total_students)
                 FROM vw_monthly_registrations), 0
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result;
