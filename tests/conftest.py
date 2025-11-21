import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import Member, Plan, Subscription, Attendance

# Test database URL (in-memory SQLite)
TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

# Test session factory
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Apply SQLite trigger
    with engine.connect() as conn:
        trigger_sql = """
        CREATE TRIGGER IF NOT EXISTS increment_check_ins
        AFTER INSERT ON attendance
        BEGIN
            UPDATE member 
            SET total_check_ins = total_check_ins + 1
            WHERE id = NEW.member_id;
        END;
        """
        conn.execute(text(trigger_sql))
        conn.commit()
    
    db = TestSessionLocal()
    yield db
    db.close()
    
    # Drop all tables after test
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_member(client):
    """Create a sample member for testing."""
    response = client.post("/members", json={
        "name": "John Doe",
        "phone": "1234567890",
        "email": "john@example.com"
    })
    return response.json()


@pytest.fixture
def sample_plan(client):
    """Create a sample plan for testing."""
    response = client.post("/plans", json={
        "name": "Monthly Plan",
        "description": "30 days access",
        "price": 99.99,
        "duration_days": 30
    })
    return response.json()


@pytest.fixture
def sample_subscription(client, sample_member, sample_plan):
    """Create a sample subscription for testing."""
    from datetime import date
    response = client.post("/subscriptions", json={
        "member_id": sample_member["id"],
        "plan_id": sample_plan["id"],
        "start_date": date.today().isoformat()
    })
    return response.json()