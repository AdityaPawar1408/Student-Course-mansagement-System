<CodeBlock language="markdown" editable>
# Database Security

1. Overview
SCMS implements database security through Django
authentication, JWT tokens, role-based authorization,
database constraints, password hashing, transaction
management and restricted database access.
2. Database Account Management
The Django application uses a dedicated MySQL account
instead of the root account.

The development account has database-scoped privileges
required for application development, migrations,
SQL installation and automated testing.

Root access is reserved for administrative operations
such as database provisioning and isolated trigger
installation.
3. Production Privilege Recommendations
A production deployment should separate:
- Database provisioning account.
- Migration and deployment account.
- Application runtime account.
- Read-only reporting account, if required.
The runtime account should receive only the privileges
needed for normal application operations.

The current development grants are not intended to
represent a fully hardened production configuration.
4. Credential Management
- Credentials are loaded from environment variables.
- The .env file is excluded from Git.
- The .env.example file contains placeholders.
- Passwords are stored using Django password hashing.
- JWT signing keys are stored outside source code.
- Credentials must not appear in logs or screenshots.
5. SQL Injection Prevention
Django ORM is used for application database operations.

Raw SQL must use parameterized queries rather than
concatenating untrusted input into SQL statements.

Stored procedures use typed parameters and input
validation.

Stored procedures alone do not guarantee protection
against every form of SQL injection.
6. Role-Based Access Control
The application supports ADMIN and STUDENT roles.

Administrators manage students, courses, analytics
and audit records.

Students can access their own profile and assigned
course through dedicated authenticated endpoints.

Student accounts must not possess administrative
Django privileges.
7. Stored Procedure Security
Business stored procedures use SQL SECURITY INVOKER.

The procedures execute using the database caller's
privileges.

Transactional procedures validate the supplied
administrator and student account information.

An actor ID is not an authentication credential.
Direct procedure access is intended for trusted
database operators.
8. View Security
SQL views use SQL SECURITY INVOKER.

Views provide reusable reporting and analytical
queries.

Some views may be updatable depending on their
definitions.

Database views do not automatically enforce JWT
authentication or application-level RBAC.
9. Transaction Security
Student updates and associated audit operations are
executed within transaction boundaries.

SQL exception handlers perform rollback and propagate
the original exception.

Row-level locks are used to protect relevant records
during transactional operations.
10. Audit Logging
Application audit records capture relevant business
actions and actor identifiers.

Audit metadata uses an allowlist of permitted fields.

Passwords and authentication tokens must never be
included in audit metadata.

Audit logs are not tamper-proof against privileged
database operators.

Direct SQL and Django administrative operations
may bypass application-level audit logging.
11. Isolated Database Testing
Transaction mutation tests use:

scms_transaction_test

Django automated tests use a separate test database.

Fault-injection triggers are temporary testing
objects and must be removed after execution.

Global MySQL binary logging and trust settings were
not weakened to enable trigger testing.
12. Security Verification
The database security review covers:
- Application database grants.
- Stored procedure security mode.
- Database view security mode.
- Recognizable password hash formats.
- Student administrative privilege restrictions.
- Valid account roles.
- Testing trigger cleanup.
- Environment file exclusion from Git.
13. Known Limitations
The current project is a development and internship
evaluation implementation.

Production deployment requires additional review of:
- Least-privilege runtime database grants.
- TLS and encrypted database connections.
- Network access restrictions.
- Backup and disaster recovery.
- Centralized security monitoring.
- Database patch management.
- Concurrency and deadlock handling.
- Secret rotation and deployment configuration.
The existing tests do not constitute an independent
penetration test or a complete security audit.
</CodeBlock>