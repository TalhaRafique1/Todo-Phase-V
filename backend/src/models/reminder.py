"""Reminder model - Task reminder configurations."""

from datetime import datetime
from typing import Optional
from uuid import uuid4
from sqlmodel import SQLModel, Field, Relationship


class Reminder(SQLModel, table=True):
    """Reminder entity for task notifications."""

    __tablename__ = "reminder"

    id: Optional[str] = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        max_length=36
    )
    task_id: str = Field(max_length=36, foreign_key="task.id", index=True)
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    
    # When to send the reminder
    reminder_datetime: datetime = Field()
    
    # How to deliver: in_app, email
    delivery_method: str = Field(default="in_app", max_length=20)
    
    # Whether reminder has been sent
    is_sent: bool = Field(default=False)
    
    # Custom message (optional)
    message: Optional[str] = Field(default=None, max_length=255)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None

    # Relationships
    task: "Task" = Relationship(back_populates="reminders")
    user: "User" = Relationship()

    class Config:
        json_schema_extra = {
            "example": {
                "reminder_datetime": "2026-02-25T09:00:00Z",
                "delivery_method": "in_app",
                "message": "Time to buy groceries!"
            }
        }


class ReminderCreate(SQLModel):
    """Schema for creating a reminder."""

    reminder_datetime: datetime
    delivery_method: str = Field(default="in_app", max_length=20)
    message: Optional[str] = Field(None, max_length=255)


class ReminderResponse(SQLModel):
    """Schema for reminder response."""

    id: str
    task_id: str
    user_id: str
    reminder_datetime: datetime
    delivery_method: str
    is_sent: bool
    message: Optional[str]
    created_at: datetime
    sent_at: Optional[datetime]


class ReminderUpdate(SQLModel):
    """Schema for updating a reminder."""

    reminder_datetime: Optional[datetime] = None
    delivery_method: Optional[str] = Field(None, max_length=20)
    message: Optional[str] = Field(None, max_length=255)
    is_sent: Optional[bool] = None
