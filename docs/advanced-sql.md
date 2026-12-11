
# Advanced SQL Implementation

## 1. Overview

The SCMS project uses Django ORM for its application
data access layer.

Additional MySQL scripts demonstrate relational
database querying, aggregation, reporting, views,
common table expressions and query optimization.

## 2. SQL Query Scripts

| File | Purpose |
|---|---|
| 01_student_queries.sql | Student retrieval and filtering |
| 02_course_queries.sql | Course enrollment and aggregation |
| 03_dashboard_queries.sql | Administrative analytics |
| 04_cte_queries.sql | Complex queries and recursive reporting |
| 05_window_functions.sql | Ranking and analytical calculations |
| 06_query_optimization.sql | Query execution plan analysis |

All files are available in sql/queries/.

## 3. SQL Concepts Implemented

- INNER JOIN
- LEFT JOIN
- CROSS JOIN
- GROUP BY
- HAVING
- CASE expressions
- Scalar subqueries
- EXISTS and NOT EXISTS
- Common Table Expressions
- Recursive Common Table Expressions
- Window functions
- SQL views
- EXPLAIN
- EXPLAIN ANALYZE

## 4. Database Views

| View | Purpose |
|---|---|
| vw_student_details | Student and course information |
| vw_course_enrollment | Enrollment statistics |
| vw_active_students | Active student profiles |
| vw_monthly_registrations | Monthly registration counts |
| vw_audit_summary | Administrative activity summary |

Views are created using:

    sql/views/01_create_views.sql

Views are verified using:

    sql/views/02_verify_views.sql

## 5. Recursive CTE Reporting

Recursive CTEs generate continuous calendar month
sequences for registration analytics.

Months without registrations are included with
zero counts.

This matches the zero-filled reporting behavior
of the dashboard API when using equivalent dates
and reporting timezones.

## 6. Window Functions

The project demonstrates:

- ROW_NUMBER for sequential ranking.
- RANK for ranking with gaps.
- DENSE_RANK for ranking without gaps.
- COUNT OVER for partition-level counts.
- SUM OVER for cumulative registrations.
- LAG for previous-month comparison.

## 7. Query Optimization

Query optimization techniques include:

- Indexed primary and foreign key lookups.
- Unique index lookups.
- Sargable date-range filtering.
- SQL-level aggregation.
- SQL-level ordering and limiting.
- Execution plan inspection.

EXPLAIN provides optimizer estimates.

EXPLAIN ANALYZE executes the query and provides
actual execution information.

## 8. Database Security

Reporting views use SQL SECURITY INVOKER.

Passwords, password hashes and authentication
tokens are excluded from reporting views.

Student names and roll numbers remain personal
information and require appropriate access control.

The SQL scripts are intended for authorized
database administrators and developers.

## 9. Verification

View results are verified against the underlying
application tables.

Verification includes:

- Student count consistency.
- Course count consistency.
- Enrollment count consistency.
- Active student count consistency.
- Audit summary consistency.
- Monthly registration count consistency.

## 10. Execution Order

1. Initialize the database.
2. Apply Django migrations.
3. Execute student and course queries.
4. Execute dashboard queries.
5. Execute CTE and window function queries.
6. Create reporting views.
7. Verify reporting views.
8. Execute query optimization scripts.

## 11. Known Limitations

- SQL scripts use UTC reporting periods.
- Monthly registration counts exclude deleted profiles.
- The current reporting month may be incomplete.
- Ordinary MySQL views are not materialized views.
- View creation is separate from Django migrations.
- SQL query results depend on existing database records.
- Index effectiveness depends on data distribution.
- Direct SQL access does not enforce application JWT
  authentication or role-based permissions.
- Query execution plans do not establish production
  performance without representative benchmarks.

## 12. Application Integration

The REST API continues to use Django ORM.

SQL views and reporting queries are provided as
supplementary database engineering deliverables.

The application does not depend on these views
for its core REST API operations.
s