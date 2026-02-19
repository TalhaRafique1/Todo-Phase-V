"""Reminders API endpoints."""

from typing import List
from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlmodel import Session

from src.database import get_db
from src.middleware.auth import get_current_user, verify_user_access
from src.models.user import UserResponse
from src.models.reminder import ReminderCreate, ReminderUpdate, ReminderResponse
from src.services.reminder_service import create_reminder_service

router = APIRouter(prefix="/api/{user_id}/tasks/{task_id}/reminders", tags=["reminders"])


@router.post("", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
async def create_reminder(
    user_id: str,
    task_id: str,
    reminder_data: ReminderCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new reminder for a task."""
    await verify_user_access(user_id, None)
    
    # Validate reminder datetime is in the future
    if reminder_data.reminder_datetime <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reminder datetime must be in the future"
        )
    
    service = create_reminder_service(db)
    reminder = service.create(task_id, user_id, reminder_data)
    
    return ReminderResponse(
        id=reminder.id,
        task_id=reminder.task_id,
        user_id=reminder.user_id,
        reminder_datetime=reminder.reminder_datetime,
        delivery_method=reminder.delivery_method,
        is_sent=reminder.is_sent,
        message=reminder.message,
        created_at=reminder.created_at,
        sent_at=reminder.sent_at
    )


@router.get("", response_model=List[ReminderResponse])
async def get_reminders(
    user_id: str,
    task_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all reminders for a task."""
    await verify_user_access(user_id, None)
    
    service = create_reminder_service(db)
    reminders = service.get_by_task(task_id, user_id)
    
    return [
        ReminderResponse(
            id=r.id,
            task_id=r.task_id,
            user_id=r.user_id,
            reminder_datetime=r.reminder_datetime,
            delivery_method=r.delivery_method,
            is_sent=r.is_sent,
            message=r.message,
            created_at=r.created_at,
            sent_at=r.sent_at
        )
        for r in reminders
    ]


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reminder(
    user_id: str,
    task_id: str,
    reminder_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a reminder."""
    await verify_user_access(user_id, None)
    
    service = create_reminder_service(db)
    success = service.delete(reminder_id, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return None


@router.put("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder(
    user_id: str,
    task_id: str,
    reminder_id: str,
    reminder_data: ReminderUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a reminder."""
    await verify_user_access(user_id, None)
    
    service = create_reminder_service(db)
    reminder = service.update(reminder_id, user_id, reminder_data)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return ReminderResponse(
        id=reminder.id,
        task_id=reminder.task_id,
        user_id=reminder.user_id,
        reminder_datetime=reminder.reminder_datetime,
        delivery_method=reminder.delivery_method,
        is_sent=reminder.is_sent,
        message=reminder.message,
        created_at=reminder.created_at,
        sent_at=reminder.sent_at
    )
