from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional

from app.database import get_db
from app.models import Member
from app.schemas import (
    MemberCreate, MemberUpdate, MemberResponse, 
    MemberListResponse, MemberStatus, ErrorResponse
)

router = APIRouter(prefix="/members", tags=["Members"])


@router.post(
    "",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        409: {"model": ErrorResponse, "description": "Phone already exists"}
    }
)
def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    """
    Create a new member.
    
    - **name**: Required - Member's full name
    - **phone**: Required - Unique phone number
    - **email**: Optional - Email address
    - **status**: Optional - active/inactive (default: active)
    """
    db_member = Member(
        name=member.name,
        phone=member.phone,
        email=member.email,
        status=member.status.value if member.status else MemberStatus.ACTIVE.value
    )
    
    try:
        db.add(db_member)
        db.commit()
        db.refresh(db_member)
        return db_member
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A member with this phone number already exists"
        )


@router.get(
    "",
    response_model=MemberListResponse,
    responses={200: {"description": "List of members"}}
)
def list_members(
    status: Optional[str] = Query(None, description="Filter by status (active/inactive)"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
    search: Optional[str] = Query(None, description="Search by name or phone"),
    db: Session = Depends(get_db)
):
    """
    List all members with optional filtering.
    
    - **status**: Filter by member status (active/inactive)
    - **skip**: Pagination offset
    - **limit**: Maximum number of results
    - **search**: Search in name or phone
    """
    query = db.query(Member)
    
    # Filter by status
    if status:
        if status.lower() not in [s.value for s in MemberStatus]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {[s.value for s in MemberStatus]}"
            )
        query = query.filter(Member.status == status.lower())
    
    # Search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Member.name.ilike(search_term)) | (Member.phone.ilike(search_term))
        )
    
    total = query.count()
    members = query.offset(skip).limit(limit).all()
    
    return MemberListResponse(members=members, total=total)


@router.get(
    "/{member_id}",
    response_model=MemberResponse,
    responses={404: {"model": ErrorResponse, "description": "Member not found"}}
)
def get_member(member_id: int, db: Session = Depends(get_db)):
    """Get a specific member by ID."""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {member_id} not found"
        )
    return member


@router.patch(
    "/{member_id}",
    response_model=MemberResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Member not found"},
        409: {"model": ErrorResponse, "description": "Phone already exists"}
    }
)
def update_member(
    member_id: int, 
    member_update: MemberUpdate, 
    db: Session = Depends(get_db)
):
    """Update a member's information."""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {member_id} not found"
        )
    
    update_data = member_update.model_dump(exclude_unset=True)
    if 'status' in update_data and update_data['status']:
        update_data['status'] = update_data['status'].value
    
    try:
        for field, value in update_data.items():
            setattr(member, field, value)
        db.commit()
        db.refresh(member)
        return member
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A member with this phone number already exists"
        )


@router.delete(
    "/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse, "description": "Member not found"}}
)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    """Delete a member."""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {member_id} not found"
        )
    
    db.delete(member)
    db.commit()
    return None