from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum

from app.database import Base


class MemberStatus(str, enum.Enum):
    """Enum for member status."""
    ACTIVE = "active"
    INACTIVE = "inactive"


class Member(Base):
    """Member model representing gym/service members."""
    __tablename__ = "member"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False, unique=True, index=True)
    email = Column(String(100), nullable=True)  # Bonus field
    join_date = Column(Date, default=date.today, nullable=False)
    status = Column(String(20), default=MemberStatus.ACTIVE.value, nullable=False)
    total_check_ins = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="member", cascade="all, delete-orphan")
    attendances = relationship("Attendance", back_populates="member", cascade="all, delete-orphan")


class Plan(Base):
    """Plan model representing subscription plans."""
    __tablename__ = "plan"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(500), nullable=True)  # Bonus field
    price = Column(Float, nullable=False)
    duration_days = Column(Integer, nullable=False)
    is_active = Column(Integer, default=1)  # Bonus: soft delete
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="plan")


class Subscription(Base):
    """Subscription model linking members to plans."""
    __tablename__ = "subscription"
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("member.id", ondelete="CASCADE"), nullable=False)
    plan_id = Column(Integer, ForeignKey("plan.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    member = relationship("Member", back_populates="subscriptions")
    plan = relationship("Plan", back_populates="subscriptions")


class Attendance(Base):
    """Attendance model tracking member check-ins."""
    __tablename__ = "attendance"
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("member.id", ondelete="CASCADE"), nullable=False)
    check_in_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    notes = Column(String(200), nullable=True)  # Bonus field
    
    # Relationships
    member = relationship("Member", back_populates="attendances")