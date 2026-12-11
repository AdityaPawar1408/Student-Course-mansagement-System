
-- =====================================================
-- SCMS: Stored Procedure Verification
-- =====================================================

USE scms_db;


-- 1. List procedure metadata

SELECT
    ROUTINE_NAME,
    ROUTINE_TYPE,
    SQL_DATA_ACCESS,
    SECURITY_TYPE,
    CREATED,
    LAST_ALTERED
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE()
AND ROUTINE_TYPE = 'PROCEDURE'
AND ROUTINE_NAME IN (
    'sp_get_all_students',
    'sp_get_student_by_id',
    'sp_get_students_by_course',
    'sp_search_students',
    'sp_get_course_enrollment',
    'sp_get_dashboard_stats',
    'sp_validate_student_registration',
    'sp_reassign_student_course',
    'sp_bulk_reassign_students'
)
ORDER BY ROUTINE_NAME;


-- 2. Verify procedure count

SELECT
    COUNT(*) AS total_procedures,
    CASE
        WHEN COUNT(*) = 9 THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE()
AND ROUTINE_TYPE = 'PROCEDURE'
AND ROUTINE_NAME IN (
    'sp_get_all_students',
    'sp_get_student_by_id',
    'sp_get_students_by_course',
    'sp_search_students',
    'sp_get_course_enrollment',
    'sp_get_dashboard_stats',
    'sp_validate_student_registration',
    'sp_reassign_student_course',
    'sp_bulk_reassign_students'
);


-- 3. Inspect procedure parameters

SELECT
    SPECIFIC_NAME AS procedure_name,
    ORDINAL_POSITION,
    PARAMETER_MODE,
    PARAMETER_NAME,
    DTD_IDENTIFIER
FROM information_schema.PARAMETERS
WHERE SPECIFIC_SCHEMA = DATABASE()
AND LEFT(SPECIFIC_NAME, 3) = 'sp_'
ORDER BY
    SPECIFIC_NAME,
    ORDINAL_POSITION;


-- 4. Verify security configuration

SELECT
    ROUTINE_NAME,
    SECURITY_TYPE,
    SQL_DATA_ACCESS
FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = DATABASE()
AND ROUTINE_TYPE = 'PROCEDURE'
AND LEFT(ROUTINE_NAME, 3) = 'sp_'
ORDER BY ROUTINE_NAME;


-- 5. Verify read-only procedures

CALL sp_get_all_students();

CALL sp_search_students('', 10, 0);

CALL sp_get_course_enrollment(NULL);

CALL sp_get_dashboard_stats();
