from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional

from app.database import get_db
from app.models import Plan
from app.schemas import PlanCreate, PlanResponse, PlanListResponse, ErrorResponse

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.post(
    "",
    response_model=PlanResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        409: {"model": ErrorResponse, "description": "Plan name already exists"}
    }
)
def create_plan(plan: PlanCreate, db: Session = Depends(get_db)):
    """
    Create a new subscription plan.
    
    - **name**: Required - Plan name (e.g., "Monthly", "Quarterly")
    - **description**: Optional - Plan description
    - **price**: Required - Plan price (must be > 0)
    - **duration_days**: Required - Duration in days (must be > 0)
    """
    db_plan = Plan(
        name=plan.name,
        description=plan.description,
        price=plan.price,
        duration_days=plan.duration_days
    )
    
    try:
        db.add(db_plan)
        db.commit()
        db.refresh(db_plan)
        return db_plan
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A plan with this name already exists"
        )


@router.get(
    "",
    response_model=PlanListResponse,
    responses={200: {"description": "List of plans"}}
)
def list_plans(
    active_only: bool = Query(True, description="Show only active plans"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
    db: Session = Depends(get_db)
):
    """
    List all subscription plans.
    
    - **active_only**: Filter to show only active plans (default: true)
    - **skip**: Pagination offset
    - **limit**: Maximum number of results
    """
    query = db.query(Plan)
    
    if active_only:
        query = query.filter(Plan.is_active == 1)
    
    total = query.count()
    plans = query.offset(skip).limit(limit).all()
    
    return PlanListResponse(plans=plans, total=total)


@router.get(
    "/{plan_id}",
    response_model=PlanResponse,
    responses={404: {"model": ErrorResponse, "description": "Plan not found"}}
)
def get_plan(plan_id: int, db: Session = Depends(get_db)):
    """Get a specific plan by ID."""
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan with id {plan_id} not found"
        )
    return plan


@router.delete(
    "/{plan_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse, "description": "Plan not found"}}
)
def deactivate_plan(plan_id: int, db: Session = Depends(get_db)):
    """Soft delete (deactivate) a plan."""
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan with id {plan_id} not found"
        )
    
    plan.is_active = 0
    db.commit()
    return None