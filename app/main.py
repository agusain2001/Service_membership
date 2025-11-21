from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import init_db
from app.routers import members, plans, subscriptions, attendance

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown events."""
    # Startup: Initialize database and apply triggers
    print("Initializing database...")
    init_db()
    print("Database initialized with triggers applied.")
    yield
    # Shutdown: Cleanup if needed
    print("Application shutting down...")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
## Service Membership API

A backend API for managing service memberships (gym, coaching centre, salon, etc.)

### Features:
- **Members**: Create and manage member profiles
- **Plans**: Define subscription plans with pricing and duration
- **Subscriptions**: Assign plans to members with automatic end-date calculation
- **Attendance**: Track member check-ins with subscription validation

### Database Trigger:
The `total_check_ins` field on members is automatically updated via a database trigger
whenever a new attendance record is created.
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)


# Custom exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors.append(f"{field}: {error['msg']}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors
        }
    )


# Include routers
app.include_router(members.router)
app.include_router(plans.router)
app.include_router(subscriptions.router)
app.include_router(attendance.router)


# Additional convenience endpoints that map to router endpoints
@app.get(
    "/members/{member_id}/current-subscription",
    tags=["Members"],
    response_model=subscriptions.CurrentSubscriptionResponse
)
def get_member_subscription(member_id: int):
    """Get current subscription for a member (convenience endpoint)."""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        return subscriptions.get_member_current_subscription(member_id, db)
    finally:
        db.close()


@app.get(
    "/members/{member_id}/attendance",
    tags=["Members"],
    response_model=attendance.AttendanceListResponse
)
def get_member_attendance_records(member_id: int, skip: int = 0, limit: int = 100):
    """Get attendance records for a member (convenience endpoint)."""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        return attendance.get_member_attendance(member_id, skip, limit, db)
    finally:
        db.close()


# Health check endpoint
@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": settings.app_name}


# Root endpoint
@app.get("/", tags=["System"])
def root():
    """Root endpoint with API information."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health"
    }