from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from datetime import date, datetime

from app.database import get_db
from app.models import Attendance, Member, Subscription
from app.schemas import (
    AttendanceCheckIn, AttendanceResponse, 
    AttendanceListResponse, CheckInResponse, ErrorResponse
)

router = APIRouter(prefix="/attendance", tags=["Attendance"])


def has_active_subscription(db: Session, member_id: int) -> bool:
    """Check if member has an active subscription."""
    today = date.today()
    subscription = db.query(Subscription).filter(
        Subscription.member_id == member_id,
        Subscription.start_date <= today,
        Subscription.end_date >= today
    ).first()
    return subscription is not None


@router.post(
    "/check-in",
    response_model=CheckInResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "No active subscription"},
        404: {"model": ErrorResponse, "description": "Member not found"}
    }
)
def check_in(check_in_data: AttendanceCheckIn, db: Session = Depends(get_db)):
    """
    Record a check-in for a member.
    
    - **member_id**: Required - ID of the member checking in
    - **notes**: Optional - Additional notes for this check-in
    
    The member must have an active subscription to check in.
    The check_in_time is automatically set to the current time.
    
    **Note**: The database trigger automatically increments 
    the member's total_check_ins count.
    """
    # Validate member exists
    member = db.query(Member).filter(Member.id == check_in_data.member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {check_in_data.member_id} not found"
        )
    
    # Check for active subscription
    if not has_active_subscription(db, check_in_data.member_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active subscription for this member"
        )
    
    # Create attendance record
    # Note: The database trigger will automatically increment total_check_ins
    attendance = Attendance(
        member_id=check_in_data.member_id,
        check_in_time=datetime.utcnow(),
        notes=check_in_data.notes
    )
    
    db.add(attendance)
    db.commit()
    db.refresh(attendance)
    
    return CheckInResponse(
        success=True,
        message="Check-in successful",
        attendance=attendance
    )


@router.get(
    "",
    response_model=AttendanceListResponse,
    responses={200: {"description": "List of attendance records"}}
)
def list_all_attendance(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    date_from: date = Query(None, description="Filter from date"),
    date_to: date = Query(None, description="Filter to date"),
    db: Session = Depends(get_db)
):
    """List all attendance records with optional date filtering."""
    query = db.query(Attendance)
    
    if date_from:
        query = query.filter(Attendance.check_in_time >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        query = query.filter(Attendance.check_in_time <= datetime.combine(date_to, datetime.max.time()))
    
    query = query.order_by(Attendance.check_in_time.desc())
    total = query.count()
    attendances = query.offset(skip).limit(limit).all()
    
    return AttendanceListResponse(
        attendances=attendances,
        total=total,
        member_id=0  # 0 indicates all members
    )


# Endpoint for getting attendance by member (also accessible via /members/{id}/attendance)
@router.get(
    "/member/{member_id}",
    response_model=AttendanceListResponse,
    responses={404: {"model": ErrorResponse, "description": "Member not found"}}
)
def get_member_attendance(
    member_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all attendance records for a specific member.
    
    Returns a list of all check-ins for the member, ordered by most recent first.
    """
    # Validate member exists
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {member_id} not found"
        )
    
    query = db.query(Attendance).filter(
        Attendance.member_id == member_id
    ).order_by(Attendance.check_in_time.desc())
    
    total = query.count()
    attendances = query.offset(skip).limit(limit).all()
    
    return AttendanceListResponse(
        attendances=attendances,
        total=total,
        member_id=member_id
    )