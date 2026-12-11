
# Database Transactions and Rollback Testing

## 1. Overview

The Student and Course Management System (SCMS)
implements transactional database operations using
MySQL InnoDB and Django's transaction management.

Transaction management ensures that related business
operations are executed atomically and that database
consistency is maintained when failures occur.

The project implements transaction handling at both
the Django service layer and MySQL stored procedure
layer.

## 2. Objectives

- Maintain database consistency.
- Prevent partial student registration and updates.
- Support atomic student course reassignment.
- Support atomic bulk student reassignment.
- Maintain consistency between business records
  and audit logs.
- Verify transaction isolation and row-level locking.
- Verify automatic rollback after database failures.

## 3. ACID Properties

| Property | Implementation |
|----------|----------------|
| Atomicity | Related operations succeed or fail together. |
| Consistency | Constraints and validation preserve valid data. |
| Isolation | Transaction isolation and row locks control concurrent access. |
| Durability | Committed changes are managed by InnoDB durability mechanisms. |

The project demonstrates committed data persistence
across database transactions. Server crash recovery
and power-loss durability were not independently tested.

## 4. Transaction Management Architecture

```mermaid
flowchart TD
    A[API Request] --> B[JWT Authentication]
    B --> C[Role-Based Authorization]
    C --> D[Input Validation]
    D --> E[Transactional Service Layer]
    E --> F[Database Operation]
    F --> G[Audit Logging]
    G --> H{Successful?}
    H -->|Yes| I[Commit]
    H -->|No| J[Rollback]
    I --> K[Success Response]
    J --> L[Error Response]
```

Django API operations use transaction.atomic()
to group related database operations.

MySQL transactional stored procedures use
START TRANSACTION, COMMIT, ROLLBACK and
SQL exception handlers.

Stored procedures are separately tested database
interfaces. Django REST endpoints use the Django
service layer rather than directly calling these
stored procedures.

## 5. Isolated Testing Environment

All transaction mutation tests were executed in
a dedicated database named:

    scms_transaction_test

The main application database is:

    scms_db

The isolated database contains:

- Three fictional student profiles.
- Three courses.
- One administrator account.
- Three student accounts.
- Five SQL views.
- Nine business stored procedures.

The test accounts contain unusable placeholder
passwords and are not intended for application login.

## 6. Transaction Demonstrations

### 6.1 COMMIT

The COMMIT demonstration verifies that a successful
student course update and its corresponding audit
record remain committed.

Script:

    sql/transactions/01_commit_demo.sql

### 6.2 ROLLBACK

The ROLLBACK demonstration verifies that uncommitted
student updates and audit insertions are reversed.

Script:

    sql/transactions/02_rollback_demo.sql

### 6.3 SAVEPOINT

The SAVEPOINT demonstration verifies that selected
operations can be rolled back without reversing
earlier operations in the same transaction.

Script:

    sql/transactions/03_savepoint_demo.sql

### 6.4 Transaction Isolation

Two independent MySQL sessions were used to
demonstrate READ COMMITTED and REPEATABLE READ.

READ COMMITTED permits subsequent reads to observe
newly committed data.

REPEATABLE READ preserves the consistent snapshot
for ordinary non-locking reads within a transaction.

Script:

    sql/transactions/04_isolation_demo.sql

### 6.5 Row-Level Locking

SELECT FOR UPDATE was used to lock student records.

The demonstration verified:

- Exclusive locking of the selected student row.
- Expected lock wait timeout.
- Independent updates to another student row.
- Lock release after transaction completion.
- Successful retry after lock release.

Script:

    sql/transactions/05_locking_demo.sql

The isolation and locking scripts are manual,
two-session demonstrations.

## 7. Transactional Stored Procedures

### 7.1 Single Student Reassignment

Procedure:

    sp_reassign_student_course

Responsibilities:

- Validate administrator role.
- Validate student account.
- Validate target course.
- Lock relevant database records.
- Update the student's assigned course.
- Insert the corresponding audit record.
- Commit successful operations.
- Roll back operations on SQL exceptions.

Reassignment to the existing course is treated
as a no-op.

### 7.2 Bulk Student Reassignment

Procedure:

    sp_bulk_reassign_students

Responsibilities:

- Validate the JSON array of student IDs.
- Reject duplicate and invalid student IDs.
- Limit requests to 100 students.
- Validate administrator and target course.
- Validate requested student accounts.
- Perform a set-based course update.
- Record aggregate audit metadata.
- Commit or roll back the complete operation.

Both procedures own their transaction boundaries
and are intended for standalone database calls.

The actor ID is not an authentication credential.
Direct procedure execution is restricted to trusted
database operators.

## 8. Exception Handling

Transactional stored procedures use the following
exception handling pattern:

```sql
DECLARE EXIT HANDLER FOR SQLEXCEPTION
BEGIN
    ROLLBACK;
    RESIGNAL;
END;
```

ROLLBACK reverses transactional modifications.

RESIGNAL propagates the original exception to
the caller.

This prevents a failed business operation from
being incorrectly reported as successful.

## 9. Automated SQL Transaction Tests

### 9.1 Single Transaction Tests

Script:

    sql/tests/02_transaction_tests.sql

| Test | Description | Result |
|------|-------------|--------|
| STX-01 | Successful reassignment | PASS |
| STX-02 | Audit consistency | PASS |
| STX-03 | Same-course idempotency | PASS |
| STX-04 | Invalid course rejection | PASS |
| STX-05 | State preservation | PASS |
| STX-06 | Unauthorized actor rejection | PASS |

Total: 6 passed, 0 failed.

### 9.2 Bulk Transaction Tests

Script:

    sql/tests/03_bulk_transaction_tests.sql

| Test | Description | Result |
|------|-------------|--------|
| BTX-01 | Successful bulk reassignment | PASS |
| BTX-02 | Bulk audit consistency | PASS |
| BTX-03 | Missing student rejection | PASS |
| BTX-04 | Atomic state preservation | PASS |
| BTX-05 | Duplicate ID rejection | PASS |
| BTX-06 | Empty array rejection | PASS |
| BTX-07 | Negative ID rejection | PASS |

Total: 7 passed, 0 failed.

### 9.3 Forced Rollback Tests

Script:

    sql/tests/04_forced_rollback_tests.sql

A controlled BEFORE INSERT trigger on audit_logs
was used to deliberately raise SQLSTATE 45000.

The trigger was enabled using a session variable:

    @force_audit_failure

This allowed audit insertion failures to be
introduced after the student update operation.

| Test | Description | Result |
|------|-------------|--------|
| FRX-01 | Single failure propagation | PASS |
| FRX-02 | Single course restoration | PASS |
| FRX-03 | Single timestamp restoration | PASS |
| FRX-04 | Single audit consistency | PASS |
| FRX-05 | Bulk failure propagation | PASS |
| FRX-06 | Bulk state restoration | PASS |
| FRX-07 | Bulk audit consistency | PASS |

Total: 7 passed, 0 failed.

## 10. Debugging and Recovery

The initial forced rollback test attempt committed
an unexpected student reassignment and audit record.

The observed MySQL configuration was:

- Binary logging enabled.
- log_bin_trust_function_creators disabled.
- Application database account in use.

A trigger creation permission issue was identified
as the likely cause. The original creation error
was not captured, so the exact cause was not
conclusively established.

The following corrective actions were taken:

1. Connected using the local MySQL root account
   in the isolated transaction database.
2. Created and independently verified the trigger.
3. Confirmed the expected ERROR 1644 (45000).
4. Added a trigger existence guard to the test runner.
5. Reran all seven forced rollback tests.
6. Verified automatic rollback and audit consistency.
7. Removed the testing trigger and temporary runner.

No global MySQL security settings were weakened.

The additional audit record from the initial
unsuccessful attempt was retained as testing evidence.

Consequently, the final audit count for this test
run is five rather than four.

The successful rerun did not create additional
audit records.

## 11. Automated Testing Summary

| Test Suite | Tests | Passed |
|------------|------:|-------:|
| Authentication and RBAC | 17 | 17 |
| Course management | 30 | 30 |
| Student management | 40 | 40 |
| Advanced business operations | 40 | 40 |
| Dashboard analytics | 35 | 35 |
| SQL procedure validation | 10 | 10 |
| Single transaction tests | 6 | 6 |
| Bulk transaction tests | 7 | 7 |
| Forced rollback tests | 7 | 7 |
| Total | 192 | 192 |

Django automated tests: 162.

SQL automated tests: 30.

Transaction-specific automated tests: 20.

Manual transaction demonstrations and additional
integrity checks are counted separately.

The test pass rate is not equivalent to code
coverage or proof of complete correctness.

## 12. Security Considerations

- Transaction mutation tests use an isolated database.
- Fault injection is controlled by a session variable.
- Trigger creation requires appropriate privileges.
- Elevated privileges are used only for the isolated
  testing operation.
- Testing triggers must be removed after execution.
- Database credentials must not be committed.
- SQL procedures are not substitutes for JWT
  authentication and API authorization.
- Direct SQL fixture preparation bypasses the
  application audit service.
- Application audit logs are not tamper-proof
  against privileged database operators.

## 13. Final Integrity Verification

Script:

    sql/tests/05_final_integrity_checks.sql

The script checks:

- Student-user referential integrity.
- Student-course referential integrity.
- Valid student account roles.
- Unique student roll numbers.
- Unique course codes.
- Unique user email addresses.
- Positive course durations.
- Final student fixture state.
- Testing trigger cleanup.
- Temporary test runner cleanup.
- Business procedure and view counts.
- Disabled session fault injection.
- Absence of known test fixtures and the testing
  trigger in the main application database.

The final audit count for the current test run
is five records.

## 14. Known Limitations

- Testing does not cover every possible concurrent
  transaction interleaving.
- Deadlock recovery requires additional testing.
- Server crash recovery has not been tested.
- Not every malformed JSON input is covered.
- The trigger existence guard does not prove
  trigger behavior on every future execution.
- Interrupted test execution may require manual
  trigger cleanup.
- Audit auto-increment values may contain gaps
  following failed or rolled-back operations.
- Main database fixture checks are not a complete
  comparison of every application record.

## 15. Conclusion

The transaction demonstrations and automated tests
verify atomic student reassignment, controlled
failure recovery, audit consistency, transaction
isolation and row-level locking for the tested
scenarios.

The project demonstrates practical database
transaction management at both the application
and stored procedure layers.
