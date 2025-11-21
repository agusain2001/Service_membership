Service Membership API
A FastAPI backend for managing service memberships (gym, coaching centre, salon, etc.)

Features
Members Management: Create, list, update, and delete members
Plans Management: Create and manage subscription plans
Subscriptions: Assign plans to members with automatic end-date calculation
Attendance Tracking: Check-in functionality with subscription validation
Database Trigger: Automatic total_check_ins counter via database trigger
Tech Stack
Framework: FastAPI (Python 3.9+)
Database: PostgreSQL (preferred) or SQLite
ORM: SQLAlchemy 2.0
Validation: Pydantic v2
Quick Start
1. Clone & Setup Virtual Environment
bash
git clone <repository-url>
cd service-membership-api

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
2. Install Dependencies
bash
pip install -r requirements.txt
3. Configure Database
Create a .env file from the example:

bash
cp .env.example .env
Edit .env to configure your database:

For PostgreSQL (recommended):

env
DATABASE_URL=postgresql://username:password@localhost:5432/membership_db
For SQLite:

env
DATABASE_URL=sqlite:///./membership.db
4. Create PostgreSQL Database (if using PostgreSQL)
bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE membership_db;
\q
5. Run the Application
bash
uvicorn app.main:app --reload
The API will be available at http://localhost:8000

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc
Database Trigger
Location
The trigger SQL is defined in migrations/triggers.sql

What It Does
Automatically increments total_check_ins on the member table whenever a new attendance record is inserted.

How It's Applied
The trigger is automatically applied when the application starts (via the init_db() function in app/database.py).

Manual Application (if needed)
PostgreSQL:

bash
psql -U username -d membership_db -f migrations/triggers.sql
SQLite:

bash
sqlite3 membership.db < migrations/triggers.sql
API Endpoints
Members
Method	Endpoint	Description
POST	/members	Create a new member
GET	/members	List all members (filter: ?status=active)
GET	/members/{id}	Get member by ID
PATCH	/members/{id}	Update member
DELETE	/members/{id}	Delete member
GET	/members/{id}/current-subscription	Get active subscription
GET	/members/{id}/attendance	Get attendance records
Plans
Method	Endpoint	Description
POST	/plans	Create a new plan
GET	/plans	List all plans
GET	/plans/{id}	Get plan by ID
DELETE	/plans/{id}	Deactivate plan
Subscriptions
Method	Endpoint	Description
POST	/subscriptions	Create subscription
GET	/subscriptions/{id}	Get subscription by ID
Attendance
Method	Endpoint	Description
POST	/attendance/check-in	Record check-in
GET	/attendance	List all attendance
Example Requests
Create a Member
bash
curl -X POST http://localhost:8000/members \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "1234567890",
    "email": "john@example.com"
  }'
Response:

json
{
  "id": 1,
  "name": "John Doe",
  "phone": "1234567890",
  "email": "john@example.com",
  "join_date": "2025-01-15",
  "status": "active",
  "total_check_ins": 0,
  "created_at": "2025-01-15T10:30:00"
}
Create a Plan
bash
curl -X POST http://localhost:8000/plans \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Monthly Plan",
    "description": "30 days unlimited access",
    "price": 99.99,
    "duration_days": 30
  }'
Create a Subscription
bash
curl -X POST http://localhost:8000/subscriptions \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1,
    "plan_id": 1,
    "start_date": "2025-01-15"
  }'
Response: (end_date auto-calculated)

json
{
  "id": 1,
  "member_id": 1,
  "plan_id": 1,
  "start_date": "2025-01-15",
  "end_date": "2025-02-14",
  "created_at": "2025-01-15T10:35:00"
}
Check In
bash
curl -X POST http://localhost:8000/attendance/check-in \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1
  }'
Response:

json
{
  "success": true,
  "message": "Check-in successful",
  "attendance": {
    "id": 1,
    "member_id": 1,
    "check_in_time": "2025-01-15T10:40:00",
    "notes": null
  }
}
Check-in Without Active Subscription (Error)
bash
curl -X POST http://localhost:8000/attendance/check-in \
  -H "Content-Type: application/json" \
  -d '{"member_id": 999}'
Response:

json
{
  "detail": "No active subscription for this member"
}
List Members with Status Filter
bash
curl "http://localhost:8000/members?status=active"
Get Current Subscription
bash
curl http://localhost:8000/members/1/current-subscription
Running Tests
bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_api.py

# Verbose output
pytest -v
Project Structure
service-membership-api/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application
│   ├── config.py         # Configuration settings
│   ├── database.py       # Database connection & triggers
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   └── routers/
│       ├── __init__.py
│       ├── members.py
│       ├── plans.py
│       ├── subscriptions.py
│       └── attendance.py
├── migrations/
│   └── triggers.sql      # Database trigger definitions
├── tests/
│   ├── __init__.py
│   ├── conftest.py       # Test fixtures
│   └── test_api.py       # API tests
├── .env.example
├── requirements.txt
└── README.md
Error Handling
The API returns appropriate HTTP status codes:

Code	Description
200	Success
201	Created
204	No Content (successful delete)
400	Bad Request (e.g., no active subscription)
404	Not Found
409	Conflict (e.g., duplicate phone)
422	Validation Error
License
MIT License

