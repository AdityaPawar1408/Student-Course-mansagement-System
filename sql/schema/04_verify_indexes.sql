-- =====================================================
-- Purpose: Inspect database indexes and query plans
-- =====================================================

USE scms_db;

-- 1. Application table indexes

SHOW INDEX FROM users;
SHOW INDEX FROM students;
SHOW INDEX FROM courses;
SHOW INDEX FROM audit_logs;


-- 2. Consolidated index information

SELECT
    TABLE_NAME,
    INDEX_NAME,
    NON_UNIQUE,
    SEQ_IN_INDEX,
    COLUMN_NAME,
    INDEX_TYPE,
    CARDINALITY

FROM information_schema.STATISTICS

WHERE TABLE_SCHEMA = DATABASE()

AND TABLE_NAME IN (
    'users',
    'students',
    'courses',
    'audit_logs'
)

ORDER BY
    TABLE_NAME,
    INDEX_NAME,
    SEQ_IN_INDEX;


-- 3. Student lookup execution plan

EXPLAIN

SELECT
    student_id,
    full_name,
    roll_number,
    course_id

FROM students

WHERE roll_number = 'STU001';


-- 4. Course-wise student retrieval

EXPLAIN

SELECT
    s.student_id,
    s.full_name,
    s.roll_number,
    c.course_name

FROM students AS s

INNER JOIN courses AS c
    ON s.course_id = c.course_id

WHERE c.course_code = 'PY101';


-- 5. Registration date filtering

EXPLAIN

SELECT
    student_id,
    created_at

FROM students

WHERE created_at >=
    DATE_SUB(UTC_TIMESTAMP(), INTERVAL 6 MONTH);


-- 6. Recent administrative activity

EXPLAIN

SELECT
    audit_id,
    action,
    resource_type,
    created_at

FROM audit_logs

ORDER BY created_at DESC, audit_id DESC

LIMIT 10;