# Installation and local execution

## 1. Prerequisites

Windows PowerShell, Git, Python compatible with the pinned requirements, and a running MySQL Server. A browser and internet access for CDN frontend assets are needed. Install the Python/MySQL build prerequisites if mysqlclient has no compatible wheel for your environment.

Clone the repository using the clone URL on its GitHub page, then open the cloned folder in VS Code.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If activation is blocked, use `.\.venv\Scripts\python.exe` instead of `python` in subsequent commands.

## 2. Configure MySQL

Connect using MySQL Workbench or the MySQL CLI as a database administrator. For a fresh local installation, run the following SQL, replacing the password placeholder with a strong unique password. If the user already exists, configure it separately rather than resetting an existing account unexpectedly.

```sql
CREATE DATABASE IF NOT EXISTS scms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'scms_user'@'127.0.0.1' IDENTIFIED BY 'REPLACE_WITH_STRONG_LOCAL_PASSWORD';
GRANT ALL PRIVILEGES ON scms_db.* TO 'scms_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON `test\_scms\_db`.* TO 'scms_user'@'127.0.0.1';
```

These are local development grants, not recommended production runtime privileges. The test grant permits Django to create its separate test database. No global administrator grants are needed.

## 3. Environment variables

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(64)); print(secrets.token_urlsafe(64))"
code .env
```

Use the two independently generated values for SECRET_KEY and JWT_SIGNING_KEY. Configure the existing template with the following values; retain any additional settings required by the repository.

```dotenv
SECRET_KEY=REPLACE_WITH_FIRST_GENERATED_SECRET
JWT_SIGNING_KEY=REPLACE_WITH_SECOND_GENERATED_SECRET
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=scms_db
DB_USER=scms_user
DB_PASSWORD=REPLACE_WITH_MYSQL_PASSWORD
DB_HOST=127.0.0.1
DB_PORT=3306
```

Keep `.env` private. Verify `git check-ignore .env` prints `.env`.

## 4. Initialize and start

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py check
python manage.py runserver
```

Open http://127.0.0.1:8000/. Log in as the administrator, create a course and register a student. Log out and sign in with the newly created student credentials to verify the student portal.

| Interface | URL |
|---|---|
| Web application | http://127.0.0.1:8000/ |
| Django administration | http://127.0.0.1:8000/admin/ |
| Swagger | http://127.0.0.1:8000/api/docs/ |
| ReDoc | http://127.0.0.1:8000/api/redoc/ |

## 5. Optional SQL demonstrations

Django migrations are sufficient for the core application. To install the additional views and procedures or run the SQL demonstrations, follow [SQL execution instructions](../sql/README.md). Do not import the schema dump over a migrated database. Do not run destructive transaction fixtures against the main application database.

## 6. Verification

```powershell
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test -v 1
python manage.py spectacular --file docs/schema.yaml --validate
```

In Swagger, obtain an access token using the login endpoint and authorize with the access token (without duplicating the Bearer prefix). Never share the token in screenshots.

## Troubleshooting

| Symptom | Check |
|---|---|
| MySQL connection refused | Server service, host and port |
| Access denied | MySQL account host, password and schema grants |
| Test database creation fails | Separate test schema grant |
| Missing Python module | Active virtual environment and requirements |
| Template or static asset missing | Repository files, Django template/static settings and browser cache |
| HTTP 401 | Missing, invalid or expired token |
| HTTP 403 | Role lacks permission |
| HTTP 409 | Operation conflicts with current resource state |

This guide targets local development. Do not expose Django runserver or DEBUG=True to the public internet.
