# RLES — Random Lab Evaluation System

A full-stack Django web application for colleges where faculty members conduct lab experiments, randomly assign questions to students, evaluate them, and maintain marks.

---

## Prerequisites

- Python 3.10+
- PostgreSQL (or SQLite for quick start)
- pip

---

## Quick Start (SQLite — no extra setup)

```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py makemigrations core
python manage.py migrate

# 4. (Optional) Load sample data
python manage.py seed_data

# 5. Start the server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** to access the application.

---

## PostgreSQL Setup

1. Create a database:

```sql
CREATE DATABASE rles_db;
CREATE USER rles_user WITH PASSWORD 'rles_pass';
ALTER ROLE rles_user SET client_encoding TO 'utf8';
ALTER ROLE rles_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE rles_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE rles_db TO rles_user;
```

2. Update `rles_project/settings.py` → uncomment the PostgreSQL `DATABASES` block and comment out the SQLite block.

3. Run migrations and start the server as shown above.

---

## Sample Credentials (after `seed_data`)

| Subject Name | Semester-Year | Password |
|---|---|---|
| Data Structures | sem05-2026 | faculty123 |
| Operating Systems | sem05-2026 | faculty123 |

---

## Features

- Faculty signup & login (Django auth)
- Student management (shared across matching faculty)
- Lab creation with dynamic questions
- Random experiment assignment
- Marks entry & read-only marks report
- CSV export, search, pagination
- Beautiful Bootstrap 5 UI with sidebar navigation
- Dashboard analytics

---

## Tech Stack

- **Backend:** Django 4.2, Django REST Framework
- **Frontend:** HTML, CSS, Bootstrap 5, JavaScript
- **Database:** PostgreSQL / SQLite
- **Auth:** Django Authentication + Session Auth
