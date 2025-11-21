# Service Membership API

A FastAPI backend to manage service memberships for gyms, coaching centres, salons, and similar subscription‑based businesses.

## Overview

This project provides a clean and modular backend system to handle members, plans, subscriptions, and attendance tracking. It includes automatic subscription end‑date calculation and a database trigger that keeps the total check‑ins counter accurate without extra application logic.

## Features

* **Members Management**: Create, view, update, delete members
* **Plans Management**: Create and manage subscription plans
* **Subscriptions**: Assign plans and auto‑calculate end dates
* **Attendance Tracking**: Check‑in system with subscription validation
* **Database Trigger**: Auto‑increments `total_check_ins` on check‑in
* **Full API Documentation** via Swagger and ReDoc

## Tech Stack

* **Framework**: FastAPI (Python 3.9+)
* **Database**: PostgreSQL (recommended) or SQLite
* **ORM**: SQLAlchemy 2.0
* **Validation**: Pydantic v2

---

## Quick Start

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd service-membership-api

python -m venv venv
# macOS/Linux\ nsource venv/bin/activate
# Windows
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Database

Create a `.env` file:

```bash
cp .env.example .env
```

Set your database connection:

**PostgreSQL (recommended)**

```
DATABASE_URL=postgresql://username:password@localhost:5432/membership_db
```

**SQLite**

```
DATABASE_URL=sqlite:///./membership.db
```

### 4. Create PostgreSQL Database (if needed)

```bash
psql -U postgres
CREATE DATABASE membership_db;
\q
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

API available at:

* Swagger UI: `http://localhost:8000/docs`
* ReDoc: `http://localhost:8000/redoc`

---

## Database Trigger

### Location

`migrations/triggers.sql`

### Purpose

Updates `members.total_check_ins` automatically when a new attendance record is inserted.

### Auto‑Application

Triggers are applied at app startup inside `init_db()` in `database.py`.

### Manual Application

**PostgreSQL:**

```bash
psql -U username -d membership_db -f migrations/triggers.sql
```

**SQLite:**

```bash
sqlite3 membership.db < migrations/triggers.sql
```

---

## API Endpoints

### Members

| Method | Endpoint                           | Description                              |
| ------ | ---------------------------------- | ---------------------------------------- |
| POST   | /members                           | Create a member                          |
| GET    | /members                           | List members (supports `?status=active`) |
| GET    | /members/{id}                      | Get member by ID                         |
| PATCH  | /members/{id}                      | Update member                            |
| DELETE | /members/{id}                      | Delete member                            |
| GET    | /members/{id}/current-subscription | Get active subscription                  |
| GET    | /members/{id}/attendance           | Get attendance records                   |

### Plans

| Method | Endpoint    | Description     |
| ------ | ----------- | --------------- |
| POST   | /plans      | Create a plan   |
| GET    | /plans      | List plans      |
| GET    | /plans/{id} | Get plan by ID  |
| DELETE | /plans/{id} | Deactivate plan |

### Subscriptions

| Method | Endpoint            | Description            |
| ------ | ------------------- | ---------------------- |
| POST   | /subscriptions      | Create subscription    |
| GET    | /subscriptions/{id} | Get subscription by ID |

### Attendance

| Method | Endpoint             | Description     |
| ------ | -------------------- | --------------- |
| POST   | /attendance/check-in | Record check‑in |
| GET    | /attendance          | List attendance |

---

## Example Requests

### Create Member

```bash
curl -X POST http://localhost:8000/members \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "1234567890",
    "email": "john@example.com"
  }'
```

### Create Plan

```bash
curl -X POST http://localhost:8000/plans \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Monthly Plan",
    "description": "30 days unlimited access",
    "price": 99.99,
    "duration_days": 30
  }'
```

### Create Subscription

```bash
curl -X POST http://localhost:8000/subscriptions \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1,
    "plan_id": 1,
    "start_date": "2025-01-15"
  }'
```

### Member Check‑In

```bash
curl -X POST http://localhost:8000/attendance/check-in \
  -H "Content-Type: application/json" \
  -d '{"member_id": 1}'
```

---

## Running Tests

```bash
pytest
pytest --cov=app
pytest tests/test_api.py
pytest -v
```

---

## Project Structure

```
service-membership-api/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── routers/
│       ├── members.py
│       ├── plans.py
│       ├── subscriptions.py
│       └── attendance.py
├── migrations/
│   └── triggers.sql
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── .env.example
├── requirements.txt
└── README.md
```

---

## Error Handling

| Code | Meaning          |
| ---- | ---------------- |
| 200  | Success          |
| 201  | Created          |
| 204  | No Content       |
| 400  | Bad Request      |
| 404  | Not Found        |
| 409  | Conflict         |
| 422  | Validation Error |

---

## License

MIT License
