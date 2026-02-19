"""TaskEvent model - Audit log for task operations."""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import uuid4
from sqlmodel import SQLModel, Field, Relationship


class TaskEvent(SQLModel, table=True):
    """Task event entity for audit logging and event sourcing."""

    __tablename__ = "task_event"

    id: Optional[str] = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        max_length=36
    )
    task_id: str = Field(max_length=36, foreign_key="task.id", index=True)
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    
    # Event type: TASK_CREATED, TASK_UPDATED, TASK_DELETED, TASK_COMPLETED, TASK_RECURRED
    event_type: str = Field(max_length=50)
    
    # Correlation ID for tracing related events
    correlation_id: str = Field(max_length=36)
    
    # State before the change (JSON)
    before_state: Optional[Dict[str, Any]] = Field(default=None, sa_column_kwargs={"nullable": True})
    
    # State after the change (JSON)
    after_state: Optional[Dict[str, Any]] = Field(default=None, sa_column_kwargs={"nullable": True})
    
    # Additional metadata (JSON)
    metadata: Optional[Dict[str, Any]] = Field(default=None, sa_column_kwargs={"nullable": True})
    
    occurred_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    task: "Task" = Relationship(back_populates="events")
    user: "User" = Relationship()

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "TASK_CREATED",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
                "before_state": None,
                "after_state": {
                    "id": "task-id",
                    "title": "Buy groceries",
                    "priority": 2
                }
            }
        }


class TaskEventCreate(SQLModel):
    """Schema for creating a task event."""

    task_id: str
    user_id: str
    event_type: str
    correlation_id: str
    before_state: Optional[Dict[str, Any]] = None
    after_state: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class TaskEventResponse(SQLModel):
    """Schema for task event response."""

    id: str
    task_id: str
    user_id: str
    event_type: str
    correlation_id: str
    before_state: Optional[Dict[str, Any]]
    after_state: Optional[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    occurred_at: datetime


class TaskEventFilter(SQLModel):
    """Schema for filtering task events."""
    
    event_type: Optional[str] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
