from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
from typing import Optional, List
from enum import Enum
import re


class MemberStatus(str, Enum):
    """Enum for member status."""
    ACTIVE = "active"
    INACTIVE = "inactive"


# ============ Member Schemas ============

class MemberBase(BaseModel):
    """Base schema for Member."""
    name: str = Field(..., min_length=1, max_length=100, description="Member's full name")
    phone: str = Field(..., min_length=1, max_length=20, description="Phone number")
    email: Optional[str] = Field(None, max_length=100, description="Email address")
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        # Remove spaces and check if valid
        cleaned = re.sub(r'\s+', '', v)
        if not re.match(r'^[\d\+\-\(\)]+$', cleaned):
            raise ValueError('Invalid phone number format')
        return cleaned
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', v):
            raise ValueError('Invalid email format')
        return v.lower()


class MemberCreate(MemberBase):
    """Schema for creating a member."""
    status: Optional[MemberStatus] = MemberStatus.ACTIVE


class MemberUpdate(BaseModel):
    """Schema for updating a member."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, min_length=1, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    status: Optional[MemberStatus] = None


class MemberResponse(BaseModel):
    """Schema for member response."""
    id: int
    name: str
    phone: str
    email: Optional[str]
    join_date: date
    status: str
    total_check_ins: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class MemberListResponse(BaseModel):
    """Schema for list of members."""
    members: List[MemberResponse]
    total: int


# ============ Plan Schemas ============

class PlanBase(BaseModel):
    """Base schema for Plan."""
    name: str = Field(..., min_length=1, max_length=100, description="Plan name")
    description: Optional[str] = Field(None, max_length=500)
    price: float = Field(..., gt=0, description="Plan price")
    duration_days: int = Field(..., gt=0, description="Duration in days")


class PlanCreate(PlanBase):
    """Schema for creating a plan."""
    pass


class PlanResponse(BaseModel):
    """Schema for plan response."""
    id: int
    name: str
    description: Optional[str]
    price: float
    duration_days: int
    is_active: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PlanListResponse(BaseModel):
    """Schema for list of plans."""
    plans: List[PlanResponse]
    total: int


# ============ Subscription Schemas ============

class SubscriptionCreate(BaseModel):
    """Schema for creating a subscription."""
    member_id: int = Field(..., gt=0, description="Member ID")
    plan_id: int = Field(..., gt=0, description="Plan ID")
    start_date: date = Field(..., description="Subscription start date")


class SubscriptionResponse(BaseModel):
    """Schema for subscription response."""
    id: int
    member_id: int
    plan_id: int
    start_date: date
    end_date: date
    created_at: datetime
    plan: Optional[PlanResponse] = None
    member: Optional[MemberResponse] = None
    
    class Config:
        from_attributes = True


class CurrentSubscriptionResponse(BaseModel):
    """Schema for current subscription response."""
    subscription: Optional[SubscriptionResponse]
    is_active: bool
    message: str


# ============ Attendance Schemas ============

class AttendanceCheckIn(BaseModel):
    """Schema for check-in request."""
    member_id: int = Field(..., gt=0, description="Member ID")
    notes: Optional[str] = Field(None, max_length=200)


class AttendanceResponse(BaseModel):
    """Schema for attendance response."""
    id: int
    member_id: int
    check_in_time: datetime
    notes: Optional[str]
    
    class Config:
        from_attributes = True


class AttendanceListResponse(BaseModel):
    """Schema for list of attendance records."""
    attendances: List[AttendanceResponse]
    total: int
    member_id: int


class CheckInResponse(BaseModel):
    """Schema for check-in response."""
    success: bool
    message: str
    attendance: Optional[AttendanceResponse] = None


# ============ Error Schemas ============

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    detail: str
    error_code: Optional[str] = None