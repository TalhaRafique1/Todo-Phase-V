"""Reminder service for managing task reminders."""

from datetime import datetime
from typing import List, Optional
from sqlmodel import Session, select

from src.models.reminder import Reminder, ReminderCreate, ReminderUpdate
from src.services.event_service import create_event_service


class ReminderService:
    """Service for managing reminders."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(
        self,
        task_id: str,
        user_id: str,
        reminder_data: ReminderCreate
    ) -> Reminder:
        """Create a new reminder.
        
        Args:
            task_id: Task ID
            user_id: User ID
            reminder_data: Reminder creation data
            
        Returns:
            Created Reminder instance
        """
        reminder = Reminder(
            task_id=task_id,
            user_id=user_id,
            **reminder_data.dict()
        )
        self.db.add(reminder)
        self.db.commit()
        self.db.refresh(reminder)
        return reminder
    
    def get_by_id(
        self,
        reminder_id: str,
        user_id: str
    ) -> Optional[Reminder]:
        """Get a reminder by ID.
        
        Args:
            reminder_id: Reminder ID
            user_id: User ID for authorization
            
        Returns:
            Reminder instance or None
        """
        reminder = self.db.exec(
            select(Reminder).where(
                Reminder.id == reminder_id,
                Reminder.user_id == user_id
            )
        ).first()
        return reminder
    
    def get_by_task(
        self,
        task_id: str,
        user_id: str
    ) -> List[Reminder]:
        """Get all reminders for a task.
        
        Args:
            task_id: Task ID
            user_id: User ID
            
        Returns:
            List of Reminder instances
        """
        reminders = self.db.exec(
            select(Reminder).where(
                Reminder.task_id == task_id,
                Reminder.user_id == user_id
            ).order_by(Reminder.reminder_datetime)
        ).all()
        return reminders
    
    def get_due_reminders(self) -> List[Reminder]:
        """Get all reminders that are due to be sent.
        
        Returns:
            List of Reminder instances due for delivery
        """
        now = datetime.utcnow()
        
        reminders = self.db.exec(
            select(Reminder).where(
                Reminder.reminder_datetime <= now,
                Reminder.is_sent == False
            ).order_by(Reminder.reminder_datetime)
        ).all()
        
        return reminders
    
    def mark_as_sent(self, reminder_id: str) -> bool:
        """Mark a reminder as sent.
        
        Args:
            reminder_id: Reminder ID
            
        Returns:
            True if updated, False if not found
        """
        reminder = self.db.get(Reminder, reminder_id)
        if not reminder:
            return False
        
        reminder.is_sent = True
        reminder.sent_at = datetime.utcnow()
        self.db.add(reminder)
        self.db.commit()
        return True
    
    def delete(self, reminder_id: str, user_id: str) -> bool:
        """Delete a reminder.
        
        Args:
            reminder_id: Reminder ID
            user_id: User ID
            
        Returns:
            True if deleted, False if not found
        """
        reminder = self.get_by_id(reminder_id, user_id)
        if not reminder:
            return False
        
        self.db.delete(reminder)
        self.db.commit()
        return True
    
    def update(
        self,
        reminder_id: str,
        user_id: str,
        reminder_data: ReminderUpdate
    ) -> Optional[Reminder]:
        """Update a reminder.
        
        Args:
            reminder_id: Reminder ID
            user_id: User ID
            reminder_data: Reminder update data
            
        Returns:
            Updated Reminder instance or None
        """
        reminder = self.get_by_id(reminder_id, user_id)
        if not reminder:
            return None
        
        update_data = reminder_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(reminder, field, value)
        
        self.db.add(reminder)
        self.db.commit()
        self.db.refresh(reminder)
        return reminder


def create_reminder_service(db: Session) -> ReminderService:
    """Factory function to create ReminderService instance."""
    return ReminderService(db)
