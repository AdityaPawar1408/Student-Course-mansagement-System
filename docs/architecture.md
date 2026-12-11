# System architecture

SCMS uses a modular Django monolith. Browser pages consume REST endpoints through a shared JavaScript API client; business logic and persistence remain server-side.

```mermaid
flowchart TD
    A[Administrator] --> UI[Django templates and JavaScript]
    S[Student] --> UI
    UI -->|JWT authenticated HTTP| API[Django REST Framework]
    SW[Swagger UI] --> API
    API --> AUTH[Accounts and role permissions]
    AUTH --> ST[Student management]
    AUTH --> CO[Course management]
    AUTH --> DA[Dashboard analytics]
    AUTH --> AU[Audit log queries]
    ST --> SV[Transactional student service]
    SV --> ORM[Django ORM]
    CO --> ORM
    DA --> ORM
    AU --> ORM
    AUTH --> ORM
    SV --> AL[Audit service via management views]
    CO --> AL
    AL --> ORM
    ORM --> DB[(MySQL)]
    SQL[Trusted SQL operator] -->|Views and stored procedures| DB
```

## Responsibilities

| Module | Responsibility |
|---|---|
| accounts | Custom user model, login, refresh, logout, current user |
| students | Student CRUD, validation, lifecycle, reassignment |
| courses | Course CRUD, enrollment lists and assigned course |
| dashboard | Aggregated analytics |
| audit | Operation recording and read-only retrieval |
| frontend | Template pages and browser API integration |
| common | Shared permissions, throttling and error handling |
| config | Settings and URL configuration |

## Student registration flow

```mermaid
sequenceDiagram
    actor Admin
    participant UI as Web interface
    participant API as Student API
    participant Service as Student service
    participant DB as MySQL
    Admin->>UI: Submit registration
    UI->>API: POST students with JWT
    API->>API: Check admin permission and validate input
    API->>Service: Create student
    Service->>DB: Create user and student in transaction
    Service-->>API: Student instance
    API->>DB: Record audit operation within transaction
    API-->>UI: 201 Created after successful transaction
    UI-->>Admin: Refresh student list
```

Validation failures prevent invalid writes; exceptions within the atomic operation roll back its changes. SQL routines are an additional trusted-operator interface, not a substitute for HTTP authentication. Django migrations are the authoritative application schema.
