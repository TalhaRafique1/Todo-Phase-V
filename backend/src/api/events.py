"""Events API endpoints for audit log access."""

from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session

from src.database import get_db
from src.middleware.auth import get_current_user, verify_user_access
from src.models.user import UserResponse
from src.models.event import TaskEventResponse, TaskEventFilter
from src.services.event_service import create_event_service, EventService

router = APIRouter(prefix="/api/{user_id}/tasks/{task_id}/events", tags=["events"])


@router.get("", response_model=List[TaskEventResponse])
async def get_task_events(
    user_id: str,
    task_id: str,
    event_type: str = None,
    from_date: str = None,
    to_date: str = None,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get audit log events for a specific task.
    
    Returns all events (created, updated, completed, deleted) for a task.
    """
    # Verify user owns the task
    await verify_user_access(user_id, None)  # Credentials from Depends
    
    # Build filters
    filters = TaskEventFilter()
    if event_type:
        filters.event_type = event_type
    if from_date:
        filters.from_date = from_date
    if to_date:
        filters.to_date = to_date
    
    # Get events
    service = create_event_service(db)
    events = service.get_events_by_task(task_id, user_id, filters)
    
    return events


@router.get("/all", response_model=List[TaskEventResponse])
async def get_user_events(
    user_id: str,
    limit: int = 100,
    offset: int = 0,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all audit log events for a user across all tasks.
    
    Returns paginated list of events with most recent first.
    """
    # Verify user identity
    await verify_user_access(user_id, None)
    
    # Get events
    service = create_event_service(db)
    events = service.get_events_by_user(user_id, limit, offset)
    
    return events
