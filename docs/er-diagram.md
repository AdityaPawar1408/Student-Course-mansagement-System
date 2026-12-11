# Entity relationship diagram

The diagram shows the four principal application tables. Django framework, permissions, session, migration and JWT blacklist tables are omitted for readability.

```mermaid
erDiagram
    USERS ||--o| STUDENTS : has_profile
    COURSES ||--o{ STUDENTS : enrolls
    USERS o|--o{ AUDIT_LOGS : performs
    USERS {
        bigint user_id PK
        varchar email UK
        varchar password
        varchar role
        boolean is_active
        boolean is_staff
        boolean is_superuser
        datetime date_joined
        datetime last_login
    }
    COURSES {
        bigint course_id PK
        varchar course_name
        varchar course_code UK
        int course_duration
        datetime created_at
        datetime updated_at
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

## Constraints and relationships

- User to student: one-to-zero-or-one; each student has exactly one user. User deletion cascades through the Django ORM to the student profile.
- Course to student: one-to-many; each student must have one course. Django protects courses with enrolled students from deletion.
- User to audit log: optional actor relationship; deleting an actor sets the reference to null through the ORM while preserving the actor ID snapshot.
- Audit resource IDs are logical references, not foreign keys to student or course tables, allowing historical records to survive deletion.
- Email, course code and roll number are unique. Course duration is positive and measured in months. User roles are restricted to ADMIN and STUDENT.
- Student-role consistency is enforced by application logic; the diagram does not imply a cross-table database check constraint.

See the migrations and SQL schema export for exact physical column types, nullability, indexes and database-level foreign-key behavior.
