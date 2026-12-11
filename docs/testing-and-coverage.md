# Automated Testing and Code Coverage

## 1. Overview

The Student and Course Management System (SCMS) implements a comprehensive automated testing strategy to validate business functionality, database integrity, authentication, authorization, transaction management, API behavior and administrative operations.

The testing strategy combines Django automated tests, Django REST Framework API tests, MySQL stored procedure tests, transaction tests and database integrity checks.

## 2. Testing Technology

| Tool | Purpose |
|---|---|
| Django Test Framework | Unit and integration testing |
| Django REST Framework APITestCase | REST API testing |
| unittest.mock | Dependency mocking and failure simulation |
| Coverage.py | Statement and branch coverage analysis |
| Ruff | Python linting and formatting |
| MySQL | Database and transaction testing |
| drf-spectacular | OpenAPI schema validation |

## 3. Automated Test Inventory

| Module | Tests |
|---|---:|
| Authentication and role-based access control | 17 |
| Course management | 30 |
| Student management | 40 |
| Advanced business operations | 40 |
| Dashboard analytics | 35 |
| User manager edge cases | 14 |
| Course edge cases | 15 |
| Student edge cases | 20 |
| Audit and common utilities | 16 |
| Admin and configuration | 17 |
| **Total Django tests** | **244** |
| SQL automated tests | 30 |
| **Total automated tests** | **274** |

An additional 15 database integrity checks were completed during the database engineering phase. These checks are counted separately from the automated test inventory.

## 4. Coverage Improvement

The initial Django test suite contained 162 automated tests with 93.92% combined statement and branch coverage.

Five additional testing groups introduced 82 new test methods, increasing the Django test suite by 50.62%.

| Phase | Additional Tests | Cumulative Tests |
|---|---:|---:|
| Baseline | 0 | 162 |
| Group A: User manager | 14 | 176 |
| Group B: Course edge cases | 15 | 191 |
| Group C: Student edge cases | 20 | 211 |
| Group D: Audit and common utilities | 16 | 227 |
| Group E: Admin and configuration | 17 | 244 |

Final measured coverage is recorded in `docs/test-results/coverage-final.txt`.

## 5. Testing Scope

### 5.1 Authentication and Authorization

- JWT login and refresh operations
- Invalid credential rejection
- Role-based access control
- Inactive account restrictions
- Refresh token blacklisting
- Student record ownership permissions
- Invalid and blacklisted token handling

### 5.2 Course Management

- Course creation, retrieval, update and deletion
- Unique course code validation
- Course duration validation
- Searching, filtering, ordering and pagination
- Enrollment relationship protection
- Transaction rollback on database failures

### 5.3 Student Management

- Student registration and account creation
- Student profile retrieval and modification
- Course reassignment
- Duplicate email and roll number validation
- Password validation and secure password storage
- Activation and deactivation
- Bulk course reassignment
- Transaction rollback and defensive service validation

### 5.4 Audit Logging

- Audit record persistence
- Historical actor snapshot preservation
- Anonymous actor handling
- Top-level metadata allowlist filtering
- Read-only audit administration

### 5.5 Dashboard Analytics

- Student and course statistics
- Course enrollment distribution
- Monthly registration trends
- Popular courses
- Recent activity
- Database query efficiency

### 5.6 Common Utilities and Configuration

- Standardized API error responses
- Unexpected exception handling
- Permission validation
- Admin display methods
- Annotated database queries
- Related-object loading configuration
- Development-only URL registration

### 5.7 Database Testing

- Stored procedure validation
- Transaction commit and rollback
- Bulk transaction processing
- Forced failure rollback
- Database integrity verification

## 6. Running Automated Tests

Run the complete Django test suite:

```powershell
python manage.py test -v 2
```

Run individual coverage improvement groups:

```powershell
python manage.py test tests.test_user_manager -v 2
python manage.py test tests.test_course_edge_cases -v 2
python manage.py test tests.test_student_edge_cases -v 2
python manage.py test tests.test_audit_and_common -v 2
python manage.py test tests.test_admin_behavior -v 2
```

## 7. Generating Coverage Reports

```powershell
python -m coverage erase
python -m coverage run manage.py test -v 2
python -m coverage report -m
python -m coverage html
python -m coverage xml
```

The HTML report is generated in `htmlcov/`, and the XML report is generated as `coverage.xml`.

Coverage is measured using the project's configured application and common utility source directories, excluding migrations and test files.

## 8. Code Quality Verification

```powershell
python -m ruff check .
python -m ruff format --check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py spectacular --file docs/schema.yaml --validate
```

## 9. Testing Evidence

| File | Description |
|---|---|
| coverage-baseline.txt | Initial coverage report |
| user-manager-tests.txt | Group A test results |
| course-edge-case-tests.txt | Group B test results |
| student-edge-case-tests.txt | Group C test results |
| audit-common-tests.txt | Group D test results |
| admin-behavior-tests.txt | Group E test results |
| coverage-final-tests.txt | Complete Django regression results |
| coverage-final.txt | Final measured coverage report |

Testing evidence is maintained under `docs/test-results/`.

SQL testing instructions and evidence are documented separately in the database testing documentation.

## 10. Limitations

High code coverage demonstrates that measured execution paths have been exercised but does not guarantee the absence of defects or security vulnerabilities.

Mock-based failure tests do not replace real concurrent database testing. Admin permission tests do not constitute complete browser-based administrative testing. Development URL configuration tests do not replace production deployment validation.

Audit metadata filtering operates on allowed top-level keys and does not provide comprehensive sensitive-data sanitization.

Dependency vulnerability scanning, production configuration hardening, expanded security testing and continuous integration are addressed in subsequent project phases.

## 11. Conclusion

The coverage improvement phase expanded the Django automated test suite from 162 to 244 tests while maintaining successful regression testing, code quality checks and OpenAPI schema validation.

The project has completed 274 automated Django and SQL tests across its testing phases, providing a strong foundation for subsequent security hardening and deployment preparation.