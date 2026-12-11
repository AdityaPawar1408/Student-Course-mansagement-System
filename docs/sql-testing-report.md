<CodeBlock language="markdown" editable>
# SQL Testing and Verification Report

1. Project Information
Project: Student and Course Management System

Backend: Django and Django REST Framework

Database: MySQL

Storage Engine: InnoDB
2. Testing Objectives
- Verify database schema correctness.
- Verify primary and foreign key constraints.
- Verify unique and check constraints.
- Verify database indexes.
- Verify advanced SQL queries.
- Verify database views.
- Verify stored procedure validation.
- Verify transactional operations.
- Verify automatic rollback.
- Verify audit consistency.
- Verify isolation and row-level locking.
- Verify application regression behavior.
3. Testing Environment
Application database:

scms_db

Isolated transaction database:

scms_transaction_test

Django test database:

test_scms_db

Transaction mutation tests were performed using
fictional test fixtures in the isolated database.
4. SQL Implementation Summary
Component	Quantity
SQL source files	30
Advanced SQL examples	51
Database views	5
Business stored procedures	9
Read and validation procedures	7
Transactional procedures	2
SQL automated test cases	30
Final isolated integrity checks	15

Generated setup files are excluded from the SQL
source file count.
5. Automated Test Results
Test Suite	Total	Passed	Failed
Authentication and RBAC	17	17	0
Course management	30	30	0
Student management	40	40	0
Advanced business operations	40	40	0
Dashboard analytics	35	35	0
SQL procedure validation	10	10	0
Single transaction tests	6	6	0
Bulk transaction tests	7	7	0
Forced rollback tests	7	7	0
Total	192	192	0

Django tests: 162

SQL tests: 30

Final planned test-case pass rate: 100%

The pass rate describes the listed test cases
and is not a measure of code coverage.
6. SQL Test Scripts
Script	Purpose
01_procedure_tests.sql	Stored procedure validation
02_transaction_tests.sql	Single reassignment testing
03_bulk_transaction_tests.sql	Bulk reassignment testing
04_forced_rollback_tests.sql	Fault-injection testing
05_final_integrity_checks.sql	Final integrity verification

Location:

sql/tests/

The final integrity script is counted separately
from the 192 automated test cases.
7. Manual Transaction Demonstrations
Demonstration	Result
COMMIT	Verified
ROLLBACK	Verified
SAVEPOINT	Verified
READ COMMITTED	Verified
REPEATABLE READ	Verified
Row-level locking	Verified
Lock wait timeout	Verified
Lock release and retry	Verified

These demonstrations are not included in the
automated test-case total.
8. Forced Rollback Debugging
The initial fault-injection attempt produced an
unexpected committed reassignment.

A trigger creation privilege issue was identified
as the likely cause.

The exact original creation error was not captured.

The trigger was subsequently created using the local
administrative account and independently verified.

A trigger existence guard was added to the test
runner.

All seven forced rollback tests passed on the
corrected execution.

The additional audit record from the initial
attempt was retained.

The final isolated audit count was five records.
9. Main Database Synchronization
The corrected transactional procedures were
reinstalled in scms_db.

The following were verified:
- Both corrected transactional procedure definitions.
- Nine installed business procedures.
- Five installed database views.
- InnoDB storage engines.
- Unchanged business table row counts.
- Absence of known transaction test fixtures.
- Absence of the testing trigger.
- Successful read-only procedure execution.
- Ten SQL validation tests passed again.
Row-count preservation is not a complete comparison
of every stored record.
10. Regression Testing
The Django regression suite was executed after
transaction testing.

All 162 Django tests passed.

System checks reported no issues.

No pending model changes were detected.
11. Testing Evidence
Primary reports:
- transaction-regression-results.txt
- test-results/sql-validation-results.txt
Screenshots:

docs/screenshots/

Raw reports and screenshots must be reviewed for
credentials, tokens and personal information before
being published.
12. Testing Limitations
The testing scope does not include every possible
concurrent transaction sequence, production-scale
load testing, crash recovery, penetration testing
or exhaustive malformed input testing.

The results demonstrate correctness for the
implemented and executed scenarios.
13. Conclusion
The final planned automated test suite passed
successfully.

The SQL implementation demonstrates database
design, constraints, query optimization, reporting
views, stored procedures, transaction management
and controlled rollback recovery.

The database module is ready for final repository
review and internship evaluation.
</CodeBlock>