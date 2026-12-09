
-- ==========================================
-- Student and Course Management System
-- Database Initialization Script
-- ==========================================

-- Create project database
CREATE DATABASE IF NOT EXISTS scms_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE scms_db;

-- Create the application user separately.
-- Replace the password placeholder before use.

-- CREATE USER 'scms_user'@'127.0.0.1'
-- IDENTIFIED BY 'your-secure-password';

-- GRANT ALL PRIVILEGES ON scms_db.*
-- TO 'scms_user'@'127.0.0.1';

-- Verify database
SELECT DATABASE() AS database_name;
