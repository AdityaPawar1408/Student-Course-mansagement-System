
# Student and Course Management System (SCMS)

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Django](https://img.shields.io/badge/Django-5.2-green)
![MySQL](https://img.shields.io/badge/Database-MySQL-orange)
![DRF](https://img.shields.io/badge/API-Django_REST_Framework-red)
![Authentication](https://img.shields.io/badge/Auth-JWT-purple)
![Tests](https://img.shields.io/badge/Automated_Tests-274-brightgreen)
![Coverage](https://img.shields.io/badge/Backend_Coverage-100%25-brightgreen)

## Overview

The Student and Course Management System (SCMS) is a full-stack academic management application developed as part of a backend engineering internship assignment.

The system provides secure, transactional and efficient management of students and courses through RESTful APIs and a responsive web interface.

The project emphasizes relational database design, optimized database queries, role-based access control, transaction management, API validation, automated testing and maintainable software architecture.

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Getting Started](#getting-started)
- [Application Access](#application-access)
- [Evaluation Workflow](#evaluation-workflow)
- [API Reference](#api-reference)
- [Database Design](#database-design)
- [Advanced SQL](#advanced-sql)
- [Testing and Quality Assurance](#testing-and-quality-assurance)
- [Security](#security)
- [Screenshots](#screenshots)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)
- [Scope and Limitations](#scope-and-limitations)
- [Author](#author)

---

## Features

### Administrator

- Secure administrator authentication.
- Complete student CRUD operations.
- Complete course CRUD operations.
- Student registration with existing course validation.
- Student search, filtering, sorting and pagination.
- Retrieve students with associated course details.
- Retrieve course-wise student lists.
- Individual student course reassignment.
- Bulk student course reassignment.
- Student account activation and deactivation.
- Multiple student deletion modes.
- Protected deletion of courses with enrolled students.
- Read-only audit logs.
- Interactive administrative dashboard.

### Student

- Secure student authentication.
- View personal profile information.
- View assigned course details.
- Restricted access to administrative operations.
- Responsive student portal.

### Dashboard and Analytics

- Total student count.
- Active and inactive student statistics.
- Course enrollment statistics.
- Monthly registration trends.
- Popular courses.
- Recent management activity.
- Interactive charts.
- Periodic data refresh.

### Database

- Relational database architecture.
- Primary and foreign key constraints.
- Unique email addresses, roll numbers and course codes.
- Mandatory student-course association.
- Transactional business operations.
- Transaction rollback and savepoint demonstrations.
- Database indexing and query optimization.
- Five SQL views.
- Nine stored procedures.

### REST API

- RESTful API architecture.
- JWT access and refresh tokens.
- Refresh token rotation and blacklisting.
- Role-based access control.
- Request validation.
- Standardized handled errors.
- Swagger UI and ReDoc documentation.
- API versioning.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django 5.2 |
| REST API | Django REST Framework |
| Database | MySQL |
| ORM | Django ORM |
| Database Driver | mysqlclient |
| Authentication | SimpleJWT |
| API Documentation | drf-spectacular, Swagger UI, ReDoc |
| Frontend | Django Templates, HTML, CSS, JavaScript |
| UI Framework | Bootstrap 5 |
| Data Visualization | Chart.js |
| Icons | Lucide |
| Testing | Django Test Runner |
| Test Coverage | coverage.py |
| Code Quality | Ruff |
| Version Control | Git and GitHub |

---

## System Architecture

The application follows a modular monolithic architecture with separation between presentation, API, business logic and database layers.

```mermaid
flowchart TD
    A[Administrator / Student] --> B[Responsive Web Interface]
    B --> C[Django REST API]
    C --> D[JWT Authentication and Permissions]
    D --> E[Serializers and Validation]
    E --> F[Business Logic and Services]
    F --> G[Django ORM]
    G --> H[(MySQL Database)]
    F --> I[Audit Logging]
    I --> H
    H --> J[SQL Views and Stored Procedures]
```

### Architectural Highlights

- Separation of business logic from API views.
- Reusable serializers and permission classes.
- Transactional service-layer operations.
- Database-level integrity constraints.
- Centralized authentication and authorization.
- Modular application structure.

For detailed architecture documentation, see:

- [System Architecture](docs/architecture.md)
- [Entity Relationship Diagram](docs/er-diagram.md)
- [Database Design](docs/database-design.md)

---

## Getting Started

The following instructions describe how to install and run the project locally on Windows using PowerShell.

### Prerequisites

Ensure the following software is installed:

- Python 3.14, as used during development.
- MySQL Server.
- Git.
- A modern web browser.
- Internet connection for dependency installation and frontend CDN assets.

Node.js and npm are not required.

### Step 1: Clone the Repository

Open PowerShell or the VS Code terminal.

```powershell
git clone https://github.com/AdityaPawar1408/Student-Course-mansagement-System.git

cd Student-Course-mansagement-System
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

Ensure MySQL Server is running.

Open MySQL Workbench or the MySQL command-line client using an administrator account.

```powershell
mysql -u root -p
```

If the MySQL command is not available in PATH, use MySQL Workbench or the full path to the MySQL executable.

Execute the following SQL commands:

```sql
CREATE DATABASE IF NOT EXISTS scms_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER 'scms_user'@'127.0.0.1'
IDENTIFIED BY 'YourStrongPassword';

GRANT ALL PRIVILEGES ON scms_db.*
TO 'scms_user'@'127.0.0.1';

FLUSH PRIVILEGES;
```

Replace `YourStrongPassword` with your own secure database password.

If the database user already exists, reuse its credentials or configure a dedicated application user.

### Step 5: Configure Environment Variables

Create a local `.env` file from the provided template.

```powershell
Copy-Item .env.example .env
```

Generate a Django secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Generate a separate JWT signing key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Open `.env` and configure the following values:

```dotenv
SECRET_KEY=YOUR_FIRST_GENERATED_SECRET

DEBUG=True

ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=scms_db
DB_USER=scms_user
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_HOST=127.0.0.1
DB_PORT=3306

JWT_SIGNING_KEY=YOUR_SECOND_GENERATED_SECRET
```

Replace all placeholders with the appropriate local values.

Retain any additional configuration options provided in `.env.example`.

**Important:** Never commit the `.env` file or actual credentials to version control.

### Step 6: Apply Database Migrations

```powershell
python manage.py migrate
```

This command creates the required application tables, relationships, indexes and database constraints.

Verify the application configuration:

```powershell
python manage.py check
```

### Step 7: Create an Administrator Account

```powershell
python manage.py createsuperuser
```

Enter your preferred email address and password when prompted.

This account will be used to access the administrator dashboard.

No predefined production credentials are included in the repository.

### Step 8: Start the Application

```powershell
python manage.py runserver
```

The application will be available at:

**http://127.0.0.1:8000/**

Keep the terminal running while using the application.

### Step 9: Install Advanced SQL Components

Django migrations create the core application tables.

Custom SQL views and stored procedures are installed separately using the SQL scripts provided in the repository.

Follow the documented execution order:

[SQL Installation and Execution Guide](sql/README.md)

These components are required when evaluating the custom SQL features, but are not required for basic ORM-backed application startup.

### Step 10: Populate Initial Data

A fresh installation starts without existing student and course records.

To explore the application:

1. Sign in using the administrator account.
2. Navigate to Course Management.
3. Create one or more courses.
4. Navigate to Student Management.
5. Register students and assign existing courses.
6. Explore dashboard statistics and audit logs.
7. Log out and sign in using a registered student's credentials.

Example fictional course data:

| Course Name | Course Code | Duration |
|---|---|---|
| Python Programming | PY101 | 3 months |
| Full Stack Development | FSD101 | 6 months |
| Data Science | DS101 | 6 months |
| Artificial Intelligence | AI101 | 6 months |
| Database Management | DB101 | 3 months |

For detailed setup instructions, see the [Installation Guide](docs/installation.md).

---

## Application Access

Once the Django development server is running, the following interfaces are available:

| Interface | URL |
|---|---|
| Login | http://127.0.0.1:8000/ |
| Administrator Dashboard | http://127.0.0.1:8000/dashboard/ |
| Student Management | http://127.0.0.1:8000/students/ |
| Course Management | http://127.0.0.1:8000/courses/ |
| Audit Logs | http://127.0.0.1:8000/audit-logs/ |
| Student Portal | http://127.0.0.1:8000/student-portal/ |
| Swagger UI | http://127.0.0.1:8000/api/docs/ |
| ReDoc | http://127.0.0.1:8000/api/redoc/ |
| OpenAPI Schema | http://127.0.0.1:8000/api/schema/ |
| Django Administration | http://127.0.0.1:8000/admin/ |

---

## Evaluation Workflow

The following workflow is recommended for evaluating the assignment requirements and additional features.

| No. | Test Scenario | Expected Result |
|---|---|---|
| 1 | Administrator login | Administrator dashboard opens |
| 2 | Create a course | Course is saved successfully |
| 3 | Register a student | Student is associated with an existing course |
| 4 | Register with invalid course ID | Validation error |
| 5 | Register duplicate email | Validation error |
| 6 | Register duplicate roll number | Validation error |
| 7 | Retrieve all students | Student list includes course details |
| 8 | Retrieve course-wise students | Matching students are returned |
| 9 | Update student details | Changes are saved |
| 10 | Reassign student course | Student is associated with the new course |
| 11 | Bulk course reassignment | Selected students are reassigned |
| 12 | Delete an enrolled course | Deletion is rejected |
| 13 | Deactivate a student | Student account is disabled |
| 14 | Activate a student | Student account is enabled |
| 15 | Delete a student permanently | Student and associated account are removed |
| 16 | Student login | Personal student portal opens |
| 17 | Student requests administrative API | Access is denied |
| 18 | Review audit logs | Recorded management operations are displayed |
| 19 | Review dashboard | Database-driven statistics are displayed |
| 20 | Execute isolated SQL transaction tests | Transaction and rollback behavior is verified |

---

## API Reference

### Base URL

```text
http://127.0.0.1:8000/api/v1/
```

Protected endpoints require a valid JWT access token.

```http
Authorization: Bearer <access_token>
```

### Authentication APIs

| Method | Endpoint | Access |
|---|---|---|
| POST | `/auth/login/` | Public |
| POST | `/auth/refresh/` | Refresh token required |
| POST | `/auth/logout/` | Authenticated |
| GET | `/auth/me/` | Authenticated |

### Student APIs

| Method | Endpoint | Access |
|---|---|---|
| GET | `/students/` | Admin |
| POST | `/students/` | Admin |
| GET | `/students/{id}/` | Admin |
| PUT | `/students/{id}/` | Admin |
| PATCH | `/students/{id}/` | Admin |
| DELETE | `/students/{id}/` | Admin |
| POST | `/students/{id}/activate/` | Admin |
| POST | `/students/{id}/deactivate/` | Admin |
| POST | `/students/bulk-reassign/` | Admin |
| GET | `/students/me/` | Student |

### Course APIs

| Method | Endpoint | Access |
|---|---|---|
| GET | `/courses/` | Admin |
| POST | `/courses/` | Admin |
| GET | `/courses/{id}/` | Admin |
| PUT | `/courses/{id}/` | Admin |
| PATCH | `/courses/{id}/` | Admin |
| DELETE | `/courses/{id}/` | Admin |
| GET | `/courses/{id}/students/` | Admin |
| GET | `/courses/my-course/` | Student |

### Dashboard APIs

| Method | Endpoint | Access |
|---|---|---|
| GET | `/dashboard/stats/` | Admin |
| GET | `/dashboard/course-enrollment/` | Admin |
| GET | `/dashboard/registration-trends/` | Admin |
| GET | `/dashboard/popular-courses/` | Admin |
| GET | `/dashboard/recent-activity/` | Admin |

### Audit Log APIs

| Method | Endpoint | Access |
|---|---|---|
| GET | `/audit-logs/` | Admin |
| GET | `/audit-logs/{id}/` | Admin |

### Example API Requests

#### Administrator Login

```http
POST /api/v1/auth/login/
Content-Type: application/json
```

```json
{
    "email": "admin@example.com",
    "password": "YOUR_ADMIN_PASSWORD"
}
```

Use the administrator credentials created during installation.

#### Create Course

```http
POST /api/v1/courses/
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
    "course_name": "Data Science",
    "course_code": "DS101",
    "course_duration": 6
}
```

#### Register Student

```http
POST /api/v1/students/
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
    "roll_number": "STU001",
    "full_name": "Demo Student",
    "email": "student1@example.com",
    "password": "YOUR_STRONG_STUDENT_PASSWORD",
    "phone": "9876543210",
    "course_id": 1
}
```

Replace `course_id` with the ID of an existing course.

The password must satisfy the configured Django password validators.

#### Reassign Student Course

```http
PATCH /api/v1/students/1/
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
    "course_id": 2
}
```

#### Bulk Course Reassignment

```http
POST /api/v1/students/bulk-reassign/
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
    "student_ids": [1, 2, 3],
    "course_id": 2
}
```

Use valid student and course IDs from the database.

### Student Deletion Modes

| Mode | Behavior |
|---|---|
| `permanent` | Permanently deletes the student and associated user account |
| `deactivate` | Disables the student account while preserving records |
| `restrict` | Rejects deletion when a course association exists |

Example:

```http
DELETE /api/v1/students/1/?mode=deactivate
```

Because course assignment is mandatory, restrict mode rejects deletion of enrolled students.

Courses with enrolled students cannot be deleted.

### Interactive API Testing

1. Open http://127.0.0.1:8000/api/docs/.
2. Execute the authentication login endpoint.
3. Copy the returned access token.
4. Click the Authorize button.
5. Enter the access token as requested by Swagger.
6. Execute the protected API endpoints.

The complete API specification is available in the [OpenAPI Schema](docs/schema.yaml).

---

## Database Design

The system uses MySQL as its relational database management system.

### Core Entities

| Table | Description |
|---|---|
| `users` | Authentication, account information and roles |
| `students` | Student profile and course association |
| `courses` | Course information and duration |
| `audit_logs` | Recorded management operations |

Additional framework-managed tables support authentication, migrations, permissions and token blacklisting.

### Entity Relationships

```mermaid
erDiagram
    USERS ||--o| STUDENTS : has_profile
    COURSES ||--o{ STUDENTS : enrolls
    USERS o|--o{ AUDIT_LOGS : performs

    USERS {
        bigint user_id PK
        varchar email UK
        varchar role
        boolean is_active
        varchar password
    }

    STUDENTS {
        bigint student_id PK
        bigint user_id FK
        bigint course_id FK
        varchar roll_number UK
        varchar full_name
        varchar phone
    }

    COURSES {
        bigint course_id PK
        varchar course_name
        varchar course_code UK
        int course_duration
    }

    AUDIT_LOGS {
        bigint audit_id PK
        bigint actor_id FK
        varchar action
        varchar resource_type
        bigint resource_id
        json metadata
        datetime created_at
    }
```

The diagram presents the core application relationships. See the detailed ER diagram for additional attributes.

### Database Integrity

- Primary key constraints.
- Foreign key relationships.
- Unique email addresses.
- Unique student roll numbers.
- Unique course codes.
- Positive course duration.
- Mandatory course association.
- Protected course deletion.
- Transactional student registration and updates.

For additional information:

- [Database Design](docs/database-design.md)
- [Detailed ER Diagram](docs/er-diagram.md)

---

## Advanced SQL

The repository includes advanced SQL implementations in addition to Django ORM operations.

### SQL Views

| View | Purpose |
|---|---|
| `vw_student_details` | Combined student and course information |
| `vw_course_enrollment` | Course enrollment statistics |
| `vw_active_students` | Active student information |
| `vw_monthly_registrations` | Monthly registration statistics |
| `vw_audit_summary` | Audit activity summaries |

### Stored Procedures

| Procedure | Purpose |
|---|---|
| `sp_get_all_students` | Retrieve student records |
| `sp_get_student_by_id` | Retrieve a specific student |
| `sp_get_students_by_course` | Retrieve course-wise students |
| `sp_search_students` | Search student records |
| `sp_get_course_enrollment` | Retrieve enrollment statistics |
| `sp_get_dashboard_stats` | Retrieve dashboard statistics |
| `sp_validate_student_registration` | Validate registration information |
| `sp_reassign_student_course` | Transactional course reassignment |
| `sp_bulk_reassign_students` | Transactional bulk reassignment |

### SQL Concepts Demonstrated

- INNER JOIN and LEFT JOIN.
- Aggregate functions.
- Subqueries.
- Common Table Expressions.
- Window functions.
- Database indexing.
- Query execution plans.
- Stored procedures.
- SQL views.
- Transaction management.
- COMMIT and ROLLBACK.
- SAVEPOINT.
- Transaction isolation demonstrations.
- Row-level locking demonstrations.

### Transaction Management

Transactional operations help maintain database consistency when multiple related changes are performed.

```mermaid
flowchart TD
    A[Start Transaction] --> B[Validate Request]
    B --> C{Validation Successful?}
    C -->|No| D[Rollback]
    C -->|Yes| E[Execute Database Operations]
    E --> F{Operations Successful?}
    F -->|No| D
    F -->|Yes| G[Commit Transaction]
    D --> H[Return Error]
    G --> I[Return Success]
```

Detailed documentation:

- [Advanced SQL](docs/advanced-sql.md)
- [Stored Procedures](docs/stored-procedures.md)
- [Database Transactions](docs/database-transactions.md)
- [SQL Execution Guide](sql/README.md)

The stored procedures are intended for trusted database operators. Application authentication and authorization remain enforced through the REST API.

---

## Testing and Quality Assurance

The project includes automated backend tests, SQL tests and database integrity verification.

### Previously Recorded Test Results

| Metric | Result |
|---|---:|
| Django Automated Tests | 244 |
| SQL Automated Tests | 30 |
| Total Automated Tests | 274 |
| Additional Database Integrity Checks | 15 |
| Measured Backend Statement Coverage | 100% |
| Measured Backend Branch Coverage | 100% |

The coverage figures refer to the previously measured backend testing scope before frontend integration. They do not establish frontend coverage or guarantee the absence of defects.

### Testing Categories

- Authentication and authorization.
- User account management.
- Student CRUD operations.
- Course CRUD operations.
- Input validation.
- Duplicate record prevention.
- Course reassignment.
- Bulk operations.
- Transaction rollback.
- Database integrity.
- Audit logging.
- Dashboard analytics.
- Administrative behavior.
- Permission enforcement.

### Install Development Dependencies

```powershell
python -m pip install -r requirements-dev.txt
```

### Configure Test Database Permissions

Django creates a separate test database when executing automated tests.

If using the application database account, grant the required test database permissions from a MySQL administrator account:

```sql
GRANT ALL PRIVILEGES ON `test\_scms\_db`.*
TO 'scms_user'@'127.0.0.1';

FLUSH PRIVILEGES;
```

These permissions are intended for local development and testing.

### Run Django Tests

```powershell
python manage.py test -v 1
```

### Run Coverage Analysis

```powershell
python -m coverage run manage.py test

python -m coverage report -m
```

Generate an HTML coverage report:

```powershell
python -m coverage html
```

Open:

```text
htmlcov/index.html
```

### Run Code Quality Checks

```powershell
python -m ruff check .

python -m ruff format --check .

python manage.py check

python manage.py makemigrations --check --dry-run
```

### Validate API Schema

```powershell
python manage.py spectacular --file docs/schema.yaml --validate
```

### Run SQL Tests

SQL procedure tests, transaction tests, forced rollback tests and integrity checks are included in the repository.

Follow the execution instructions in:

- [SQL Testing Report](docs/sql-testing-report.md)
- [SQL Execution Guide](sql/README.md)

**Important:** Execute transaction and destructive SQL tests only against the designated isolated test database.

### Test Evidence

- [Testing and Coverage Documentation](docs/testing-and-coverage.md)
- [Recorded Test Reports](docs/test-results/)
- [SQL Testing Report](docs/sql-testing-report.md)

---

## Security

The application implements the following security mechanisms:

- JWT-based authentication.
- Role-based authorization.
- Administrator and student permission separation.
- Django password hashing.
- Password validation.
- Access and refresh token expiration.
- Refresh token rotation.
- Refresh token blacklisting.
- Login and token refresh throttling.
- Request validation.
- ORM-based database access.
- Transactional business operations.
- Environment-based secret management.
- Audit logging of implemented management operations.

### Security Guidelines

- Never commit `.env` files.
- Never expose database passwords or JWT signing keys.
- Use strong administrator and student passwords.
- Use dedicated database accounts.
- Avoid using real student data for demonstration.
- Disable DEBUG mode for production.
- Configure HTTPS before public deployment.

For additional information, see [Database Security](docs/database-security.md).

---

## Screenshots

### Login and Administrator Dashboard

| Login | Administrator Dashboard |
|---|---|
| ![Login](docs/screenshots/01-login.png) | ![Dashboard](docs/screenshots/02-admin-dashboard.png) |

### Student Management

| Student Management | Student Registration |
|---|---|
| ![Students](docs/screenshots/03-student-management.png) | ![Registration](docs/screenshots/04-add-student.png) |

### Course Management

| Course Management | Course Enrollment |
|---|---|
| ![Courses](docs/screenshots/05-course-management.png) | ![Enrollment](docs/screenshots/06-course-enrollment.png) |

### Audit Logs and Student Portal

| Audit Logs | Student Portal |
|---|---|
| ![Audit Logs](docs/screenshots/07-audit-logs.png) | ![Student Portal](docs/screenshots/08-student-portal.png) |

### API and Testing Evidence

Swagger UI is available at:

http://127.0.0.1:8000/api/docs/

Recorded automated test evidence is available in:

[docs/test-results/](docs/test-results/)

---

## Documentation

| Document | Description |
|---|---|
| [Installation Guide](docs/installation.md) | Environment setup and installation |
| [System Architecture](docs/architecture.md) | Application architecture |
| [ER Diagram](docs/er-diagram.md) | Database entity relationships |
| [Database Design](docs/database-design.md) | Database schema and constraints |
| [Advanced SQL](docs/advanced-sql.md) | Advanced database queries and views |
| [Stored Procedures](docs/stored-procedures.md) | Stored procedure implementation |
| [Database Transactions](docs/database-transactions.md) | Transaction and rollback mechanisms |
| [Database Security](docs/database-security.md) | Database security considerations |
| [SQL Execution Guide](sql/README.md) | SQL scripts and execution order |
| [SQL Testing Report](docs/sql-testing-report.md) | SQL test results |
| [Testing and Coverage](docs/testing-and-coverage.md) | Backend testing and coverage |
| [OpenAPI Schema](docs/schema.yaml) | Complete API specification |
| [Test Reports](docs/test-results/) | Recorded testing evidence |

---

## Troubleshooting

### MySQL Connection Error

If Django cannot connect to MySQL:

- Ensure MySQL Server is running.
- Verify database name, username and password in `.env`.
- Verify the database host and port.
- Confirm the database user has appropriate permissions.

### Missing Environment Variables

Ensure `.env` exists in the repository root and all required values are configured.

```powershell
Copy-Item .env.example .env
```

Do not overwrite an existing configured `.env` unnecessarily.

### PowerShell Activation Error

If PowerShell blocks virtual environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

.\.venv\Scripts\Activate.ps1
```

This changes the execution policy only for the current PowerShell process.

### mysqlclient Installation Error

Ensure the Python version is compatible with the pinned dependencies.

If a compatible prebuilt wheel is unavailable, installation may require Microsoft C++ Build Tools and compatible MySQL client development libraries.

### Database Tables Not Found

Execute:

```powershell
python manage.py migrate
```

### Port 8000 Already in Use

Start the application on another port:

```powershell
python manage.py runserver 8001
```

Then open:

http://127.0.0.1:8001/

### Unable to Log In

Create an administrator account:

```powershell
python manage.py createsuperuser
```

Ensure the correct email address and password are used.

### Dashboard Displays Zero Records

A fresh installation starts without existing students or courses.

Create courses and register students through the administrator interface.

### SQL Views or Stored Procedures Not Found

Django migrations do not automatically install the custom SQL views and stored procedures.

Follow the [SQL Execution Guide](sql/README.md).

### Frontend Styling or Charts Not Loading

The frontend uses CDN-hosted assets.

Ensure the browser has internet access and is not blocking the required resources.

---

## Scope and Limitations

This project is designed as a local-development internship assignment demonstration rather than a certified production deployment.

- Dashboard updates use periodic API polling rather than WebSockets.
- Frontend CDN assets require internet connectivity.
- A fresh installation requires initial data creation.
- Advanced SQL views and procedures require separate installation.
- Audit logs cover implemented management operations rather than every database modification.
- Backend coverage does not establish frontend coverage.
- Browser integration was manually verified during development.
- Production deployment requires HTTPS, secure secret management, hardened configuration and deployment-specific security review.

---

## Author

**Aditya Gorakhnath Pawar**

B.Tech – Artificial Intelligence and Data Science

K.K. Wagh Institute of Engineering Education and Research, Nashik

GitHub: [AdityaPawar1408](https://github.com/AdityaPawar1408)

Project Repository:

https://github.com/AdityaPawar1408/Student-Course-mansagement-System

---

## Acknowledgment

This project was developed as part of a backend engineering internship assignment to demonstrate practical skills in backend development, REST API design, relational database management, authentication, transaction handling, software testing and technical documentation.
