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
