
# MySQL Stored Procedures — SCMS

## 1. Overview

The SCMS project provides supplementary MySQL stored
procedures for reusable database queries, reporting,
registration prevalidation and transactional course
reassignment.

The REST API continues to use Django ORM and its
existing service layer.

## 2. Procedure Inventory

| Procedure | Purpose |
|---|---|
| sp_get_all_students | Retrieve student details |
| sp_get_student_by_id | Retrieve a specific student |
| sp_get_students_by_course | Course-wise student retrieval |
| sp_search_students | Search and pagination |
| sp_get_course_enrollment | Course enrollment statistics |
| sp_get_dashboard_stats | Dashboard statistics |
| sp_validate_student_registration | Registration prevalidation |
| sp_reassign_student_course | Single course reassignment |
| sp_bulk_reassign_students | Bulk course reassignment |

## 3. Installation Order

Apply Django migrations and create reporting views
before installing stored procedures.

Execute the following scripts in order:

1. sql/procedures/01_student_procedures.sql
2. sql/procedures/02_course_procedures.sql
3. sql/procedures/03_dashboard_procedures.sql
4. sql/procedures/04_validation_procedures.sql
5. sql/procedures/05_transactional_procedures.sql
6. sql/procedures/06_verify_procedures.sql

## 4. Example Calls

Retrieve students:

    CALL sp_get_all_students();

Retrieve all course enrollment statistics:

    CALL sp_get_course_enrollment(NULL);

Search students:

    CALL sp_search_students('Rahul', 10, 0);

Retrieve dashboard statistics:

    CALL sp_get_dashboard_stats();

## 5. Parameter Handling

The stored procedures demonstrate:

- IN parameters
- OUT parameters
- JSON array parameters
- Local variables
- Conditional statements
- Input validation
- Custom SQL exceptions

## 6. Registration Prevalidation

Registration prevalidation checks:

- Basic email format
- Required roll number
- Required full name
- Course existence
- Duplicate email
- Duplicate roll number

The procedure returns validation status and a message
through OUT parameters.

Actual student registration remains the responsibility
of the Django application service layer.

## 7. Transaction Management

Course reassignment procedures use:

- START TRANSACTION
- SELECT FOR UPDATE
- COMMIT
- ROLLBACK
- EXIT HANDLER FOR SQLEXCEPTION
- RESIGNAL

Student updates and corresponding audit records are
performed within the same transaction.

The procedures must be called from standalone database
sessions without an existing transaction.

## 8. Security

Procedures use SQL SECURITY INVOKER.

Read procedures do not expose password hashes or
authentication tokens.

Write procedures validate an active administrator
account and student account integrity.

The administrator ID parameter is an audit attribution
and validation parameter, not caller authentication.

Direct database access must be restricted to authorized
operators.

## 9. SQL Testing

Validation tests are available in:

    sql/tests/01_procedure_tests.sql

The test script contains ten validation test cases.

The temporary test runner is removed after execution.

Transactional success and rollback testing are performed
separately in an isolated database.

## 10. Known Limitations

- Stored procedures are not Django migration-managed.
- Dashboard reporting uses UTC.
- Registration prevalidation is not a replacement for
  Django validators or database constraints.
- Direct SQL does not enforce application JWT security.
- Database locks may encounter concurrency conflicts
  or deadlocks.
- The application does not depend on these procedures.
- Stored procedure DDL installation is not atomic.
- Successful write procedures commit internally.

## 11. Conclusion

The stored procedure layer demonstrates reusable SQL,
database-side validation, exception handling,
transactional operations and audit integration.
