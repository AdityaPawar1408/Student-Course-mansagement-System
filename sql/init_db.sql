-- =====================================================
-- Project: Student and Course Management System
-- Purpose: Initialize MySQL database
-- =====================================================

CREATE DATABASE IF NOT EXISTS scms_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE scms_db;

SELECT
    DATABASE() AS current_database,
    VERSION() AS mysql_version,
    @@character_set_database AS character_set,
    @@collation_database AS collation;