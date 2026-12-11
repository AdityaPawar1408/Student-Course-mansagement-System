-- =====================================================
-- Purpose: Verify database schema and table definitions
-- =====================================================

USE scms_db;

-- 1. Database information

SELECT
    DATABASE() AS database_name,
    VERSION() AS mysql_version,
    @@character_set_database AS character_set,
    @@collation_database AS collation;

-- 2. List all database tables

SHOW TABLES;

-- 3. Table information

SELECT
    TABLE_NAME,
    ENGINE,
    TABLE_COLLATION,
    TABLE_ROWS
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME;

-- 4. Application table structures

DESCRIBE users;
DESCRIBE students;
DESCRIBE courses;
DESCRIBE audit_logs;

-- 5. Actual table creation statements

SHOW CREATE TABLE users;
SHOW CREATE TABLE students;
SHOW CREATE TABLE courses;
SHOW CREATE TABLE audit_logs;

-- 6. Complete column information

SELECT
    TABLE_NAME,
    ORDINAL_POSITION,
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE,
    COLUMN_DEFAULT,
    COLUMN_KEY,
    EXTRA
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
AND TABLE_NAME IN (
    'users',
    'students',
    'courses',
    'audit_logs'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;