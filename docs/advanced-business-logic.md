
# Advanced Business Logic and Database Security

## Overview

The Student and Course Management System implements advanced
business operations using Django REST Framework, MySQL,
transactional services and role-based access control.

## Advanced Student Operations

- Account activation and deactivation.
- Permanent student and account deletion.
- Restricted deletion for enrolled students.
- Deactivation-based deletion.
- Bulk course reassignment.
- Maximum bulk batch size of 100 students.
- Duplicate and missing student ID validation.

## Transaction Management

Django transaction.atomic() ensures that related database
operations succeed or fail together.

Transactional operations include:

- Student registration.
- Student information updates.
- Student account deletion.
- Bulk course reassignment.
- Password updates and refresh token revocation.
- Business operations and corresponding audit records.

Row-level locking is used for selected student, user and
course operations to improve database consistency.

## Audit Logging

Administrative REST API operations are recorded in the
audit_logs table.

Supported actions:

- CREATE
- UPDATE
- DELETE
- ACTIVATE
- DEACTIVATE
- REASSIGN
- BULK_REASSIGN

Audit records include the administrator ID, resource type,
resource ID, controlled metadata and creation timestamp.

Audit records are accessible through read-only,
administrator-only REST API endpoints.

## Security

- JWT authentication.
- Administrator and student roles.
- Password hashing.
- Refresh token rotation and blacklisting.
- Password-change access token revocation.
- Account deactivation enforcement.
- Privileged account deletion protection.
- Controlled audit metadata.
- Environment-based credentials.
- Restricted database privileges.

## Exception Handling

Raised REST API exceptions use a standardized error envelope
while preserving existing validation fields.

## Automated Testing

Authentication and RBAC: 17 tests
Course Management: 30 tests
Student Management: 40 tests
Advanced Business Operations: 40 tests

Total: 127 tests

Test evidence is available in the docs directory.

## Known Limitations

- Audit logging covers administrative REST API operations,
  not direct SQL or Django shell modifications.
- Audit records are application-level read-only, not
  cryptographically tamper-proof.
- Restricted deletion always rejects enrolled students
  under the mandatory course relationship.
- Additional concurrency testing is required.
- Previously issued access tokens may become usable after
  account reactivation if they have not expired.
- Production logging and database privileges require
  deployment-specific configuration.
