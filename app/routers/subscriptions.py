from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from datetime import date, timedelta

from app.database import get_db
from app.models import Subscription, Member, Plan
from app.schemas import (
    SubscriptionCreate, SubscriptionResponse, 
    CurrentSubscriptionResponse, ErrorResponse
)

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


def get_active_subscription(db: Session, member_id: int) -> Subscription | None:
    """Helper function to get current active subscription for a member."""
    today = date.today()
    return db.query(Subscription).options(
        joinedload(Subscription.plan),
        joinedload(Subscription.member)
    ).filter(
        Subscription.member_id == member_id,
        Subscription.start_date <= today,
        Subscription.end_date >= today
    ).first()


@router.post(
    "",
    response_model=SubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        404: {"model": ErrorResponse, "description": "Member or Plan not found"}
    }
)
def create_subscription(
    subscription: SubscriptionCreate, 
    db: Session = Depends(get_db)
):
    """
    Create a new subscription for a member.
    
    - **member_id**: Required - ID of the member
    - **plan_id**: Required - ID of the plan
    - **start_date**: Required - Subscription start date
    
    The end_date is automatically calculated based on the plan's duration_days.
    """
    # Validate member exists
    member = db.query(Member).filter(Member.id == subscription.member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {subscription.member_id} not found"
        )
    
    # Validate plan exists and is active
    plan = db.query(Plan).filter(Plan.id == subscription.plan_id).first()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan with id {subscription.plan_id} not found"
        )
    
    if plan.is_active == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot subscribe to an inactive plan"
        )
    
    # Calculate end date
    end_date = subscription.start_date + timedelta(days=plan.duration_days)
    
    # Create subscription
    db_subscription = Subscription(
        member_id=subscription.member_id,
        plan_id=subscription.plan_id,
        start_date=subscription.start_date,
        end_date=end_date
    )
    
    db.add(db_subscription)
    
    # Activate member if inactive
    if member.status == "inactive":
        member.status = "active"
    
    db.commit()
    db.refresh(db_subscription)
    
    # Load relationships for response
    db_subscription = db.query(Subscription).options(
        joinedload(Subscription.plan),
        joinedload(Subscription.member)
    ).filter(Subscription.id == db_subscription.id).first()
    
    return db_subscription


@router.get(
    "/{subscription_id}",
    response_model=SubscriptionResponse,
    responses={404: {"model": ErrorResponse, "description": "Subscription not found"}}
)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Get a specific subscription by ID."""
    subscription = db.query(Subscription).options(
        joinedload(Subscription.plan),
        joinedload(Subscription.member)
    ).filter(Subscription.id == subscription_id).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subscription with id {subscription_id} not found"
        )
    return subscription


# This endpoint is also accessible via /members/{member_id}/current-subscription
@router.get(
    "/member/{member_id}/current",
    response_model=CurrentSubscriptionResponse,
    responses={404: {"model": ErrorResponse, "description": "Member not found"}}
)
def get_member_current_subscription(member_id: int, db: Session = Depends(get_db)):
    """
    Get the current active subscription for a member.
    
    Returns the subscription that is valid today (start_date <= today <= end_date).
    """
    # Validate member exists
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with id {member_id} not found"
        )
    
    subscription = get_active_subscription(db, member_id)
    
    if subscription:
        return CurrentSubscriptionResponse(
            subscription=subscription,
            is_active=True,
            message="Member has an active subscription"
        )
    else:
        return CurrentSubscriptionResponse(
            subscription=None,
            is_active=False,
            message="No active subscription found for this member"
        )