"""RecurrenceRule model - Defines how tasks recur over time."""

from datetime import datetime
from typing import Optional
from uuid import uuid4
from sqlmodel import SQLModel, Field, Relationship


class RecurrenceRule(SQLModel, table=True):
    """Recurrence rule entity for defining task recurrence patterns."""

    __tablename__ = "recurrence_rule"

    id: Optional[str] = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        max_length=36
    )
    task_id: str = Field(max_length=36, foreign_key="task.id", unique=True, index=True)
    
    # Frequency: DAILY, WEEKLY, MONTHLY, YEARLY
    frequency: str = Field(max_length=10)
    
    # Repeat every N units (e.g., every 2 weeks)
    interval: int = Field(default=1, ge=1)
    
    # When recurrence stops (optional)
    end_date: Optional[datetime] = None
    
    # For WEEKLY: specific days (comma-separated: "0,2,4" for Mon,Wed,Fri)
    days_of_week: Optional[str] = Field(default=None, max_length=20)
    
    # For MONTHLY: specific day of month (1-31)
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)
    
    # For YEARLY: month of year (1-12)
    month_of_year: Optional[int] = Field(default=None, ge=1, le=12)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship
    task: "Task" = Relationship(back_populates="recurrence_rule")

    class Config:
        json_schema_extra = {
            "example": {
                "frequency": "WEEKLY",
                "interval": 1,
                "days_of_week": "1,3,5",
                "end_date": "2026-12-31T23:59:59Z"
            }
        }


class RecurrenceRuleCreate(SQLModel):
    """Schema for creating a recurrence rule."""

    frequency: str = Field(min_length=1, max_length=10)
    interval: int = Field(default=1, ge=1)
    end_date: Optional[datetime] = None
    days_of_week: Optional[str] = Field(None, max_length=20)
    day_of_month: Optional[int] = Field(None, ge=1, le=31)
    month_of_year: Optional[int] = Field(None, ge=1, le=12)


class RecurrenceRuleResponse(SQLModel):
    """Schema for recurrence rule response."""

    id: str
    task_id: str
    frequency: str
    interval: int
    end_date: Optional[datetime]
    days_of_week: Optional[str]
    day_of_month: Optional[int]
    month_of_year: Optional[int]
    created_at: datetime
    updated_at: datetime
