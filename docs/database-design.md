
# Database Design — SCMS

## 1. Overview

The Student and Course Management System uses MySQL
with Django ORM to provide secure, consistent and
efficient relational data management.

## 2. Database Configuration

| Parameter | Configuration |
|---|---|
| Database | scms_db |
| DBMS | MySQL |
| Storage Engine | InnoDB |
| Character Set | utf8mb4 |
| Collation | utf8mb4_unicode_ci |
| ORM | Django ORM |
| Primary Key Strategy | Auto-increment BIGINT |

Database credentials are managed using environment
variables and excluded from version control.

## 3. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| STUDENTS : has
    COURSES ||--o{ STUDENTS : contains
    USERS o|--o{ AUDIT_LOGS : performs

    USERS {
        bigint user_id PK
        varchar email UK
        varchar password
        varchar role
        boolean is_active
        boolean is_staff
        boolean is_superuser
        datetime last_login
        datetime date_joined
    }

    STUDENTS {
        bigint student_id PK
        bigint user_id FK,UK
        bigint course_id FK
        varchar roll_number UK
        varchar full_name
        varchar phone
        datetime created_at
        datetime updated_at
    }

    COURSES {
        bigint course_id PK
        varchar course_name
        varchar course_code UK
        int course_duration
        datetime created_at
        datetime updated_at
    }

    AUDIT_LOGS {
        bigint audit_id PK
        bigint actor_id FK
        bigint actor_id_snapshot
        varchar action
        varchar resource_type
        bigint resource_id
        json metadata
        datetime created_at
    }
```

## 4. Data Dictionary

### 4.1 Users Table

| Column | Data Type | Description |
|---|---|---|
| user_id | BIGINT | Primary key |
| email | VARCHAR(254) | Unique login email |
| password | VARCHAR(128) | Hashed password |
| role | VARCHAR(20) | ADMIN or STUDENT |
| is_active | BOOLEAN | Account status |
| is_staff | BOOLEAN | Staff access |
| is_superuser | BOOLEAN | Superuser privileges |
| last_login | DATETIME | Last recorded login |
| date_joined | DATETIME | Account creation time |

### 4.2 Students Table

| Column | Data Type | Description |
|---|---|---|
| student_id | BIGINT | Primary key |
| user_id | BIGINT | Unique foreign key to users |
| course_id | BIGINT | Foreign key to courses |
| roll_number | VARCHAR(30) | Unique roll number |
| full_name | VARCHAR(150) | Student name |
| phone | VARCHAR(16) | Optional contact number |
| created_at | DATETIME | Registration timestamp |
| updated_at | DATETIME | Modification timestamp |

### 4.3 Courses Table

| Column | Data Type | Description |
|---|---|---|
| course_id | BIGINT | Primary key |
| course_name | VARCHAR(150) | Course name |
| course_code | VARCHAR(20) | Unique course code |
| course_duration | INTEGER | Duration in months |
| created_at | DATETIME | Creation timestamp |
| updated_at | DATETIME | Modification timestamp |

### 4.4 Audit Logs Table

| Column | Data Type | Description |
|---|---|---|
| audit_id | BIGINT | Primary key |
| actor_id | BIGINT | Nullable user foreign key |
| actor_id_snapshot | BIGINT | Historical actor identifier |
| action | VARCHAR(30) | Administrative operation |
| resource_type | VARCHAR(30) | Resource category |
| resource_id | BIGINT | Resource identifier |
| metadata | JSON | Operation metadata |
| created_at | DATETIME | Activity timestamp |

## 5. Database Relationships

| Relationship | Cardinality | ORM Deletion Policy |
|---|---|---|
| Users to Students | One-to-one | CASCADE |
| Courses to Students | One-to-many | PROTECT |
| Users to Audit Logs | One-to-many | SET_NULL |

Django ORM deletion policies do not necessarily
correspond to native MySQL ON DELETE rules.

## 6. Database Constraints

### Primary Keys

- users.user_id
- students.student_id
- courses.course_id
- audit_logs.audit_id

### Foreign Keys

- students.user_id references users.user_id
- students.course_id references courses.course_id
- audit_logs.actor_id references users.user_id

### Unique Constraints

- users.email
- students.user_id
- students.roll_number
- courses.course_code

### Check Constraints

- User role must be ADMIN or STUDENT.
- Course duration must be greater than or equal to one.

Student account role consistency is additionally
enforced through application-level validation.

## 7. Database Normalization

The application separates authentication, student
profiles, courses and audit information into
related tables.

This reduces unnecessary data duplication and
improves consistency.

Audit records intentionally preserve selected
historical identifiers and operation metadata.

## 8. Database Indexing

| Table | Indexed Columns | Purpose |
|---|---|---|
| users | email | Authentication |
| students | roll_number | Student lookup |
| students | user_id | User relationship |
| students | course_id | Course-wise retrieval |
| students | full_name | Name-based operations |
| students | created_at | Registration analytics |
| courses | course_code | Course lookup |
| courses | course_name | Name-based operations |
| audit_logs | created_at | Recent activity |
| audit_logs | resource_type, resource_id | Resource history |
| audit_logs | action, created_at | Action history |

Actual index selection depends on the MySQL optimizer.

## 9. Transaction Management

Django transaction.atomic() is used for:

- Student registration
- Student updates
- Course reassignment
- Student deletion
- Bulk course reassignment
- Administrative audit logging

Failed transactional operations are rolled back
to preserve database consistency.

## 10. Database Security

- Environment-based credentials
- Password hashing
- Role-based access control
- JWT authentication
- Restricted application database permissions
- ORM parameterization
- Database integrity constraints
- Administrative audit logging

## 11. SQL Scripts

| File | Purpose |
|---|---|
| sql/init_db.sql | Database initialization |
| sql/schema/01_database_schema.sql | Exported schema |
| sql/schema/02_verify_schema.sql | Schema verification |
| sql/schema/03_verify_constraints.sql | Integrity verification |
| sql/schema/04_verify_indexes.sql | Index verification |

## 12. Database Initialization

Create the database and configure the environment
variables before executing:

    python manage.py migrate

Create an administrator:

    python manage.py createsuperuser

Django migrations remain the authoritative source
for application database schema management.

## 13. Schema Portability

The schema-only SQL export can be imported into
an isolated verification database.

Verification database: scms_schema_verify

The exported schema does not contain student
records, user records or migration history data.

Do not import the exported schema into an existing
Django-managed application database.

## 14. Testing

Database verification includes:

- Primary key verification
- Foreign key verification
- Unique constraint verification
- Check constraint verification
- Orphan record detection
- Duplicate record detection
- Index verification
- SQL execution plan inspection
- Isolated schema import
- Django regression testing

Run the complete automated test suite:

    python manage.py test -v 2

## 15. Known Limitations

- ORM deletion policies may differ from native
  database deletion rules.
- Index performance depends on data distribution.
- Audit logging does not capture every direct SQL
  or shell operation.
- Schema-only exports are not complete database backups.
- Application-level business rules may not be enforced
  by direct SQL operations.

## 16. Conclusion

The SCMS database architecture provides relational
integrity, transactional consistency, secure account
management and optimized data retrieval.

The database design supports maintainable backend
development and future system expansion.
