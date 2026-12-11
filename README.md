# Student and Course Management System

A REST API-based backend application for managing
students, courses, and course assignments.

## Technology Stack

- Python 3.12
- Django 5.2 LTS
- Django REST Framework
- MySQL
- JWT Authentication
- Swagger UI
- Pytest

## Core Features

- Role-based authentication and authorization
- Student management
- Course management
- Student-course assignment
- Course-wise student retrieval
- Database transactions and validations
- REST API documentation

## Project Status

Currently under development.



## Dashboard and Analytics

The system provides an administrator-only analytics module
with optimized database aggregation and real-time
database-derived statistics.

### Available Features

- Consolidated student and course statistics
- Active and inactive student counts
- Course-wise enrollment
- Monthly registration trends
- Popular course rankings
- Recent administrative activity
- Validated reporting parameters
- Role-based access control
- Optimized database queries

### Dashboard API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| GET | /api/v1/dashboard/stats/ | Admin |
| GET | /api/v1/dashboard/course-enrollment/ | Admin |
| GET | /api/v1/dashboard/registration-trends/ | Admin |
| GET | /api/v1/dashboard/popular-courses/ | Admin |
| GET | /api/v1/dashboard/recent-activity/ | Admin |

### Example Requests

Registration trends for the previous six calendar months,
including the current month:

    GET /api/v1/dashboard/registration-trends/?months=6

Top five courses:

    GET /api/v1/dashboard/popular-courses/?limit=5

Latest ten administrative operations:

    GET /api/v1/dashboard/recent-activity/?limit=10

### Performance

| Analytics Operation | Service SQL Queries |
|---------------------|---------------------|
| Dashboard statistics | 2 |
| Course-wise enrollment | 1 |
| Registration trends | 1 |
| Popular courses | 1 |
| Recent activity | 1 |

For complete technical details, see the
[Dashboard Documentation](docs/dashboard-analytics.md).



## Automated Testing

The project contains 162 automated tests covering
authentication, authorization, CRUD operations,
transaction rollback, audit logging, account security,
dashboard analytics and database query optimization.

| Module | Tests |
|--------|-------|
| Authentication and RBAC | 17 |
| Course Management | 30 |
| Student Management | 40 |
| Advanced Business Operations | 40 |
| Dashboard and Analytics | 35 |
| Total | 162 |

### Run All Tests

    python manage.py test -v 2

### Run Dashboard Tests

    python manage.py test apps.dashboard -v 2

### Generate Coverage

    python -m coverage run --branch --source=apps,common manage.py test
    python -m coverage report -m



## Advanced Database Engineering

SCMS includes a dedicated SQL module demonstrating
database design, advanced querying, stored procedures,
transaction management and controlled failure recovery.

### Database Features

- MySQL InnoDB relational database.
- Primary and foreign key constraints.
- Unique and check constraints.
- Database indexing and query optimization.
- Advanced JOIN and aggregation queries.
- Common Table Expressions.
- Recursive CTEs.
- Window functions and ranking.
- Five reusable SQL reporting views.
- Nine business stored procedures.
- Atomic single and bulk student reassignment.
- Transaction rollback and exception propagation.
- SAVEPOINT-based partial rollback.
- Transaction isolation demonstrations.
- Row-level locking.
- Transactional audit logging.
- Isolated SQL testing environment.

### Database Module Summary

| Component | Quantity |
|-----------|---------:|
| SQL source files | 30 |
| Advanced SQL examples | 51 |
| Reporting views | 5 |
| Stored procedures | 9 |
| Automated SQL tests | 30 |

### SQL Installation

The complete SQL installation and testing guide
is available here:

[SQL Installation Guide](sql/README.md)

Django migrations remain the authoritative
application schema management mechanism.

SQL views and stored procedures are installed
separately.

### Transaction Testing

Transaction mutation tests are executed against
an isolated MySQL database.

The isolated SQL installation files can be prepared
using:

    .\scripts\prepare-transaction-sql.ps1

The utility generates database-specific SQL files
without connecting to MySQL or executing SQL.

The testing implementation verifies:

- Successful transaction commits.
- Explicit transaction rollback.
- Partial rollback using savepoints.
- READ COMMITTED isolation.
- REPEATABLE READ isolation.
- Row-level locking.
- Single student reassignment.
- Bulk student reassignment.
- Forced audit insertion failures.
- Automatic rollback and audit consistency.




## Automated Testing

SCMS includes automated application and SQL
testing suites.

| Test Suite | Passed |
|------------|-------:|
| Authentication and RBAC | 17 |
| Course Management | 30 |
| Student Management | 40 |
| Advanced Business Operations | 40 |
| Dashboard Analytics | 35 |
| SQL Procedure Validation | 10 |
| Single Transaction Testing | 6 |
| Bulk Transaction Testing | 7 |
| Forced Rollback Testing | 7 |
| Total | 192 |

### Run Django Tests

    python manage.py test -v 2

### SQL Tests

Follow the isolated database setup and execution
instructions in the SQL installation guide.

[SQL Testing Guide](sql/README.md)

### Testing Results

- Django automated tests: 162 passed.
- SQL automated tests: 30 passed.
- Combined planned test cases: 192 passed.
- Final planned test-case pass rate: 100%.

Manual transaction demonstrations and additional
integrity checks are counted separately.

The pass rate does not represent code coverage
or exhaustive correctness verification.


## Project Documentation

| Document | Description |
|----------|-------------|
| [Database Design](docs/database-design.md) | Schema, ER diagram and constraints |
| [Advanced SQL](docs/advanced-sql.md) | SQL queries and optimization |
| [Stored Procedures](docs/stored-procedures.md) | Procedure implementation |
| [Database Transactions](docs/database-transactions.md) | Transactions, rollback and locking |
| [Database Security](docs/database-security.md) | Database security practices |
| [SQL Testing Report](docs/sql-testing-report.md) | Consolidated testing results |
| [SQL Installation Guide](sql/README.md) | Database setup and SQL installation |
| [Advanced Business Logic](docs/advanced-business-logic.md) | Business operations and audit logging |
| [Dashboard Analytics](docs/dashboard-analytics.md) | Analytics endpoints and implementation |
| [OpenAPI Schema](docs/schema.yaml) | API specification |

Additional testing reports and screenshots are
available in the docs directory.



Student-Course-Management/
│
├── apps/
├── common/
├── config/
├── tests/
│
├── scripts/
│   └── prepare-transaction-sql.ps1
│
├── sql/
│   ├── init_db.sql
│   ├── README.md
│   ├── schema/
│   ├── queries/
│   ├── views/
│   ├── procedures/
│   ├── transactions/
│   └── tests/
│
├── docs/
│   ├── database-design.md
│   ├── advanced-sql.md
│   ├── stored-procedures.md
│   ├── database-transactions.md
│   ├── database-security.md
│   ├── sql-testing-report.md
│   ├── transaction-regression-results.txt
│   ├── test-results/
│   └── screenshots/
│
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md

### Testing Evidence

- [Complete Test Results](docs/all-test-results.txt)
- [Dashboard Test Results](docs/dashboard-test-results.txt)
- [Coverage Report](docs/coverage-report.txt)



## API Screenshots

### Dashboard Statistics

![Dashboard Statistics](docs/screenshots/dashboard-statistics.png)

### Registration Trends

![Registration Trends](docs/screenshots/dashboard-registration-trends.png)

### Popular Courses

![Popular Courses](docs/screenshots/dashboard-popular-courses.png)

### Automated Testing

![Automated Tests](docs/screenshots/project-162-tests.png)


Coverage results apply to the configured application source files. High coverage does not eliminate the need for security testing, concurrency testing and production deployment validation.

## Web Interface

SCMS includes a responsive web interface built using
Django Templates, Bootstrap 5, JavaScript, Chart.js,
Lucide Icons, and custom CSS.

The frontend integrates with the REST API using JWT
authentication and role-based access control.

### Administrator Features

- Interactive analytics dashboard
- Student registration and management
- Course creation and management
- Student activation and deactivation
- Individual and bulk course reassignment
- Search, filtering, sorting and pagination
- Read-only audit logs and operation details

### Student Features

- Secure student login
- Personal academic profile
- Assigned course information
- Read-only student portal

### Application Screenshots

#### Login Page

![Login](docs/screenshots/01-login.png)

#### Administrator Dashboard

![Dashboard](docs/screenshots/02-admin-dashboard.png)

#### Student Management

![Students](docs/screenshots/03-student-management.png)

#### Student Registration

![Registration](docs/screenshots/04-add-student.png)

#### Course Management

![Courses](docs/screenshots/05-course-management.png)

#### Course Enrollment

![Enrollment](docs/screenshots/06-course-enrollment.png)

#### Audit Logs

![Audit Logs](docs/screenshots/07-audit-logs.png)

#### Student Portal

![Student Portal](docs/screenshots/08-student-portal.png)

#### Swagger API Documentation

![Swagger](docs/screenshots/09-swagger-api.png)

#### Automated Testing

![Tests](docs/screenshots/10-automated-tests.png)
