<CodeBlock language="markdown" editable>
# SCMS Database and SQL Module


The SQL module provides database schema references,
advanced queries, reporting views, stored procedures,
transaction demonstrations and automated SQL tests
for the Student and Course Management System.
1. Prerequisites
- MySQL Server with InnoDB support.
- MySQL command-line client or MySQL Workbench.
- Support for CTEs, window functions and JSON_TABLE.
- Python and Django project dependencies.
- PowerShell for the provided setup utility.
The project was developed and tested using the
local MySQL development environment.
2. Directory Structure
sql/
|-- init_db.sql
|-- schema/
|-- queries/
|-- views/
|-- procedures/
|-- transactions/
|-- tests/
`-- README.md
3. Database Architecture
The primary business tables are:
- users
- students
- courses
- audit_logs
Additional Django tables support authentication,
administration, sessions and JWT token blacklisting.

The database uses foreign keys, unique constraints,
check constraints and indexes.
4. Main Application Database Setup
Step 1: Provision the Database
Connect using an authorized MySQL administrative
account.

Execute:

SOURCE sql/init_db.sql

Create the dedicated application database account
and configure the required database-scoped grants.

Use the provisioning examples as a reference and
replace placeholder passwords securely.
Step 2: Configure Django
Copy the environment template:

Copy-Item .env.example .env

Configure the database connection and secret keys.

Do not commit the .env file.
Step 3: Apply Django Migrations
From the project root:

python manage.py migrate

Django migrations are the authoritative application
schema management mechanism.

Do not import the schema snapshot into an existing
Django-managed database.
Step 4: Install SQL Views
Connect to scms_db using an authorized installation
account.

Execute:

SOURCE sql/views/01_create_views.sql
Step 5: Install Stored Procedures
Execute the scripts in this order:

SOURCE sql/procedures/01_student_procedures.sql
SOURCE sql/procedures/02_course_procedures.sql
SOURCE sql/procedures/03_dashboard_procedures.sql
SOURCE sql/procedures/04_validation_procedures.sql
SOURCE sql/procedures/05_transactional_procedures.sql

The dashboard procedure depends on the reporting
views being installed first.

SQL SECURITY INVOKER is used for business procedures
and views.

Routine and view installation is separate from
Django migrations.
5. Schema Reference
File:

schema/01_database_schema.sql

This is a schema-only snapshot.

It is intended for inspection and isolated database
verification.

The snapshot contains table definitions, not
application data.

Django migrations remain the primary mechanism for
maintaining the application database.
6. Schema Verification
Execute:

SOURCE sql/schema/02_verify_schema.sql
SOURCE sql/schema/03_verify_constraints.sql
SOURCE sql/schema/04_verify_indexes.sql

These scripts inspect database structure,
constraints and indexes.
7. Advanced SQL Queries
The queries directory contains examples covering:
- INNER JOIN and LEFT JOIN.
- Aggregation and grouping.
- Subqueries.
- Common Table Expressions.
- Recursive CTEs.
- Window functions.
- Ranking functions.
- Pagination.
- Dashboard analytics.
- EXPLAIN and query optimization.
There are 51 advanced SQL examples.
8. Database Views
View	Description
vw_student_details	Combined student details
vw_course_enrollment	Course enrollment counts
vw_active_students	Active student records
vw_monthly_registrations	Monthly registration counts
vw_audit_summary	Audit activity summary

Verify installation:

SOURCE sql/views/02_verify_views.sql
9. Stored Procedures
Procedure	Purpose
sp_get_all_students	Retrieve student records
sp_get_student_by_id	Retrieve a specific student
sp_get_students_by_course	Course-wise student retrieval
sp_search_students	Search and paginate students
sp_get_course_enrollment	Enrollment statistics
sp_get_dashboard_stats	Dashboard statistics
sp_validate_student_registration	Registration validation
sp_reassign_student_course	Atomic single reassignment
sp_bulk_reassign_students	Atomic bulk reassignment

Verify installation:

SOURCE sql/procedures/06_verify_procedures.sql

Example read operations:

CALL sp_get_all_students();
CALL sp_get_course_enrollment(NULL);
CALL sp_get_dashboard_stats();
CALL sp_search_students('', 10, 0);

Transactional procedures must be called only by
trusted database operators.

They manage their own transaction boundaries and
must not be embedded in an existing transaction.
10. Isolated Transaction Database Setup
Never execute transaction mutation demonstrations
against the main application database.

Create a dedicated empty database using an authorized
administrative account:

CREATE DATABASE scms_transaction_test
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

If this database already exists and contains data,
stop and inspect it before continuing.

Import the schema snapshot into the empty database:

USE scms_transaction_test;
SOURCE sql/schema/01_database_schema.sql

Provision appropriate database-scoped privileges
for the testing account.

Do not change the Django application's DB_NAME
to the isolated transaction database.
11. Prepare Isolated SQL Files
From the project root, execute:

.\scripts\prepare-transaction-sql.ps1

The utility generates six SQL installation files
under:

sql/transactions/setup/

The generated files target scms_transaction_test.

The original SQL source files remain unchanged.

The utility does not execute SQL or connect to MySQL.
12. Install Isolated Views and Procedures
Connect to scms_transaction_test.

Execute:

SOURCE sql/transactions/setup/01_create_views.sql
SOURCE sql/transactions/setup/01_student_procedures.sql
SOURCE sql/transactions/setup/02_course_procedures.sql
SOURCE sql/transactions/setup/03_dashboard_procedures.sql
SOURCE sql/transactions/setup/04_validation_procedures.sql
SOURCE sql/transactions/setup/05_transactional_procedures.sql

Verify that the isolated database contains five
views and nine business procedures.
13. Seed Fictional Test Data
Execute only against the empty isolated database:

SOURCE sql/transactions/00_seed_test_data.sql

The seed script creates fictional courses, students
and user accounts.

The seed operation must not be repeated against
an already populated database.
14. Transaction Demonstrations
Execute the following scripts in sequence:

SOURCE sql/transactions/01_commit_demo.sql
SOURCE sql/transactions/02_rollback_demo.sql
SOURCE sql/transactions/03_savepoint_demo.sql

The following scripts contain manual instructions
requiring two independent MySQL sessions:

sql/transactions/04_isolation_demo.sql
sql/transactions/05_locking_demo.sql

Do not execute the two-session demonstrations
as a single SOURCE command.

Follow their session-specific instructions.
15. Automated SQL Tests
Stored procedure validation tests:

SOURCE sql/tests/01_procedure_tests.sql

This script targets scms_db and validates read
and registration validation procedures without
modifying business records.

It creates and removes a testing routine.

Isolated transaction tests:

SOURCE sql/tests/02_transaction_tests.sql
SOURCE sql/tests/03_bulk_transaction_tests.sql
SOURCE sql/tests/04_forced_rollback_tests.sql

Run these scripts in the documented sequence
after preparing the isolated test fixtures.

The forced rollback suite requires privileges
to create and remove a testing trigger.

Where binary logging restrictions apply, an
authorized local administrative account may be
required for this isolated test.

Do not weaken global MySQL security settings.

Inspect every test result and SQL error.
16. Forced Rollback Cleanup
After forced rollback testing, execute:

USE scms_transaction_test;
ROLLBACK;
SET @force_audit_failure = 0;
DROP TRIGGER IF EXISTS trg_tx_test_force_failure;
DROP PROCEDURE IF EXISTS sp_test_forced_rollback;
DROP TEMPORARY TABLE IF EXISTS rollback_results;

Verify that the testing trigger is absent.

Perform cleanup even if the test execution fails.
17. Final Integrity Verification
Execute:

SOURCE sql/tests/05_final_integrity_checks.sql

The script verifies the expected fixture state,
relationships, uniqueness, account roles,
procedure counts, view counts and testing isolation.

The audit count depends on the execution history.

The documented development run retained five audit
records because an earlier unsuccessful attempt
was preserved.

A clean run following the original demonstration
sequence is expected to retain four audit records.

Inspect every reported PASS or FAIL result.
18. Testing Summary
Category	Passed
SQL procedure validation	10
Single transaction tests	6
Bulk transaction tests	7
Forced rollback tests	7
Total SQL tests	30
Django automated tests	162
Combined automated tests	192

Manual demonstrations and additional integrity
checks are counted separately.
19. Security Considerations
- Use a dedicated application database account.
- Do not use root for normal application execution.
- Never commit database passwords or secret keys.
- Restrict direct stored procedure access.
- Keep transaction tests isolated.
- Remove testing triggers after use.
- Use least-privilege accounts in production.
- Review reports for sensitive information.
20. Additional Documentation
- ../docs/database-design.md
- ../docs/advanced-sql.md
- ../docs/stored-procedures.md
- ../docs/database-transactions.md
- ../docs/database-security.md
- ../docs/sql-testing-report.md
21. Limitations
The SQL module is designed for local development
and internship evaluation.

The current tests do not provide exhaustive
concurrency, production security or crash recovery
verification.

SQL installation scripts are maintained separately
from Django migrations.

Save the file.
Important installation note
The SOURCE commands in this README assume the MySQL client was launched from the project root. On Windows, an absolute path with forward slashes can also be used, as we have done throughout development.