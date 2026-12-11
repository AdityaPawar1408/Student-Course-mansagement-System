
# Dashboard and Analytics Module

## 1. Overview

The Dashboard and Analytics module provides administrators
with real-time database-derived statistics about students,
courses, enrollment, registration trends and administrative
operations.

The module uses Django ORM aggregation and optimized
database queries to avoid unnecessary database access.

## 2. Technologies

- Django
- Django REST Framework
- MySQL
- SimpleJWT
- drf-spectacular
- Django ORM Aggregation
- Django Automated Testing Framework

## 3. Architecture

Client / Swagger UI
        |
JWT Authentication
        |
Role-Based Access Control
        |
DashboardViewSet
        |
Query Parameter Validation
        |
DashboardService
        |
Django ORM Aggregation
        |
MySQL Database

## 4. API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| GET | /api/v1/dashboard/stats/ | Admin |
| GET | /api/v1/dashboard/course-enrollment/ | Admin |
| GET | /api/v1/dashboard/registration-trends/ | Admin |
| GET | /api/v1/dashboard/popular-courses/ | Admin |
| GET | /api/v1/dashboard/recent-activity/ | Admin |

## 5. Dashboard Statistics

Provides:

- Total students
- Active students
- Inactive students
- Current-month registrations
- Total courses
- Courses with students
- Empty courses
- Active student percentage
- Average students per course
- Report generation timestamp

### Calculations

Active Student Percentage:

(Active Students / Total Students) * 100

Average Students Per Course:

Total Students / Total Courses

Both calculated metrics return zero when their
denominators are zero.

## 6. Course-Wise Enrollment

Returns enrollment statistics for every course.

Includes:

- Course ID
- Course name
- Course code
- Course duration
- Total students
- Active students
- Inactive students

Courses without students are included.

Results are ordered by total enrollment in descending
order, followed by course name and course ID.

## 7. Registration Trends

Returns chronological monthly registration counts.

Query parameter:

| Parameter | Default | Minimum | Maximum |
|-----------|---------|---------|---------|
| months | 6 | 1 | 24 |

Example:

GET /api/v1/dashboard/registration-trends/?months=12

Business rules:

- Includes the current calendar month.
- Supports reporting across calendar years.
- Returns zero for months without registrations.
- Includes active and inactive student profiles.
- Excludes future registration timestamps.
- Counts existing student profiles.

Permanently deleted students are not included in
historical registration counts.

The current month may represent a partial reporting period.

## 8. Popular Courses

Ranks courses according to total student enrollment.

Query parameter:

| Parameter | Default | Minimum | Maximum |
|-----------|---------|---------|---------|
| limit | 5 | 1 | 50 |

Business rules:

- Includes active and inactive students.
- Excludes courses without students.
- Ranks start at one.
- Uses deterministic ordering for equal counts.

## 9. Recent Administrative Activity

Returns administrative operations recorded by
the AuditLog model.

Query parameter:

| Parameter | Default | Minimum | Maximum |
|-----------|---------|---------|---------|
| limit | 10 | 1 | 100 |

Activity types include:

- CREATE
- UPDATE
- DELETE
- ACTIVATE
- DEACTIVATE
- REASSIGN
- BULK_REASSIGN

Records are ordered by creation timestamp and audit ID
in descending order.

The activity feed only contains operations captured by
the application audit service.

## 10. Security

All dashboard endpoints require:

- Valid JWT access token
- Active user account
- Administrator role

Expected authorization responses:

| User Type | HTTP Status |
|-----------|-------------|
| Administrator | 200 |
| Student | 403 |
| Anonymous | 401 |
| Inactive user | 401 |

Dashboard endpoints are read-only.

Invalid query parameters return standardized HTTP 400
error responses.

## 11. Database Optimization

The module uses:

- Count aggregation
- Conditional aggregation
- TruncMonth date grouping
- SQL-level ordering
- SQL-level result limiting
- Indexed date-range filtering

### Service-Level Query Counts

| Operation | SQL Queries |
|-----------|-------------|
| Dashboard statistics | 2 |
| Course-wise enrollment | 1 |
| Registration trends | 1 |
| Popular courses | 1 |
| Recent activity | 1 |

These counts exclude JWT authentication, middleware
and other HTTP request overhead.

### Registration Date Index

Table: students

Column: created_at

The registration date index supports date-range
filtering for registration analytics.

The actual execution plan depends on database size,
data distribution and the MySQL query optimizer.

## 12. Automated Testing

The dashboard module contains 35 automated tests.

| Category | Tests |
|----------|-------|
| Dashboard statistics | 7 |
| Course enrollment | 5 |
| Registration trends | 7 |
| Popular courses | 5 |
| Recent activity | 4 |
| Authentication and RBAC | 4 |
| Query optimization | 3 |
| Total | 35 |

Run dashboard tests:

    python manage.py test apps.dashboard -v 2

Run the complete regression suite:

    python manage.py test -v 2

Verified project test count: 162

## 13. Testing Evidence

Testing results are available in:

- docs/dashboard-test-results.txt
- docs/all-test-results.txt
- docs/coverage-report.txt
- docs/screenshots/

## 14. API Documentation

Swagger UI:

    http://127.0.0.1:8000/api/docs/

ReDoc:

    http://127.0.0.1:8000/api/redoc/

OpenAPI Schema:

    http://127.0.0.1:8000/api/schema/

## 15. Known Limitations

- Registration trends count existing student profiles,
  not immutable historical registration events.
- The current month may be incomplete.
- Audit activity does not include unrecorded direct
  SQL or shell operations.
- Query-count tests do not measure production latency.
- Index effectiveness depends on database characteristics.
- Statistics from separate queries are not guaranteed
  to represent one atomic snapshot under concurrent writes.
- Automated reporting tests use UTC fixtures.

## 16. Future Enhancements

- Date-range based analytics
- Historical registration event reporting
- CSV and Excel export
- Dashboard caching for high-traffic environments
- Frontend charts and interactive reports
- Production-scale performance benchmarking
