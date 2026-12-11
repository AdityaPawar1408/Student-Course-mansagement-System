# Student and Course Management System (SCMS)

A full-stack academic management application developed for a backend engineering internship assignment. SCMS provides transactional student and course management, role-based access, analytics, and a responsive web interface backed by MySQL.

## Features

- Administrator: student and course CRUD, search, filtering, sorting, pagination, course-wise student lists, individual and bulk reassignment, account activation/deactivation and read-only audit logs.
- Student: authenticated access to their own profile and assigned course only.
- Database: unique email, roll number and course code; mandatory course association; transactional operations and protected course deletion.
- Analytics: student statistics, registration trends, enrollment, popular courses and recent activity.
- API: JWT access/refresh tokens, refresh rotation and blacklisting, validation, standardized handled errors and interactive OpenAPI documentation.
- SQL: five views, nine stored procedures, advanced queries and isolated transaction demonstrations.

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python, Django, Django REST Framework |
| Database | MySQL, Django ORM, mysqlclient |
| Authentication | SimpleJWT |
| API documentation | drf-spectacular, Swagger UI, ReDoc |
| Frontend | Django templates, Bootstrap 5, JavaScript, Chart.js, Lucide |
| Quality | Django test runner, coverage.py, Ruff |

## Quick start (Windows PowerShell)

Install Python and MySQL Server, clone this repository using its GitHub clone URL, and open the repository directory. Follow [installation instructions](docs/installation.md) to create the database and local environment configuration. Then run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
# Configure .env and MySQL before running the following commands.
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in with the administrator account you created. Create a course, then register a student through the management interface. Use that student's credentials to access the student portal.

## API reference

All routes below are relative to `/api/v1/`. Protected requests require `Authorization: Bearer <access_token>`.

| Method | Route | Access |
|---|---|---|
| POST | auth/login/, auth/refresh/ | Public (credentials/token required) |
| POST | auth/logout/ | Authenticated |
| GET | auth/me/ | Authenticated |
| GET, POST | students/ | Admin |
| GET, PUT, PATCH, DELETE | students/{id}/ | Admin |
| POST | students/{id}/activate/, students/{id}/deactivate/ | Admin |
| POST | students/bulk-reassign/ | Admin |
| GET | students/me/ | Student |
| GET, POST | courses/ | Admin |
| GET, PUT, PATCH, DELETE | courses/{id}/ | Admin |
| GET | courses/{id}/students/ | Admin |
| GET | courses/my-course/ | Student |
| GET | dashboard/stats/, dashboard/course-enrollment/ | Admin |
| GET | dashboard/registration-trends/, dashboard/popular-courses/, dashboard/recent-activity/ | Admin |
| GET | audit-logs/, audit-logs/{id}/ | Admin |

Swagger: http://127.0.0.1:8000/api/docs/ · ReDoc: http://127.0.0.1:8000/api/redoc/ · [OpenAPI schema](docs/schema.yaml).

Student deletion supports `mode=permanent`, `mode=deactivate` and `mode=restrict`. Because course assignment is mandatory, restrict mode rejects deletion of enrolled students. Courses with enrolled students cannot be deleted.

## Architecture and database

- [System architecture](docs/architecture.md)
- [Entity relationship diagram](docs/er-diagram.md)
- [Database design](docs/database-design.md)
- [Advanced SQL](docs/advanced-sql.md)
- [Stored procedures](docs/stored-procedures.md)
- [Database transactions](docs/database-transactions.md)
- [Database security](docs/database-security.md)
- [SQL scripts and execution order](sql/README.md)

## Testing

Previously recorded results: 244 Django tests, 30 SQL automated tests and 15 separate database integrity checks. The earlier measured backend scope achieved 100% statement and branch coverage; this does not establish frontend coverage or absence of defects. Browser integration was manually verified during development.

```powershell
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 1
python -m coverage run manage.py test
python -m coverage report -m
python manage.py spectacular --file docs/schema.yaml --validate
```

See [testing and coverage](docs/testing-and-coverage.md), [SQL testing report](docs/sql-testing-report.md) and [test evidence](docs/test-results/). Run SQL tests only against the designated isolated test database.

## Screenshots

| Login | Administrator dashboard |
|---|---|
| ![Login](docs/screenshots/01-login.png) | ![Dashboard](docs/screenshots/02-admin-dashboard.png) |
| **Student management** | **Course management** |
| ![Students](docs/screenshots/03-student-management.png) | ![Courses](docs/screenshots/05-course-management.png) |
| **Audit logs** | **Student portal** |
| ![Audit](docs/screenshots/07-audit-logs.png) | ![Portal](docs/screenshots/08-student-portal.png) |

[Registration modal](docs/screenshots/04-add-student.png) · [Enrollment modal](docs/screenshots/06-course-enrollment.png) · [Swagger](docs/screenshots/09-swagger-api.png) · [Test results](docs/screenshots/10-automated-tests.png)

## Scope and limitations

The project is a local-development internship demonstration, not a certified production deployment. Dashboard updates use periodic API polling. Frontend CDN assets require internet access. Audit records cover implemented management operations rather than every database modification. Production deployment requires HTTPS, secret management, hardened settings and a deployment-specific security review. Never commit `.env`, real credentials, tokens or personal student data.
