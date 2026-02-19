"""Recurrence service for managing recurring tasks."""

from datetime import datetime, timedelta
from typing import Optional, List
from sqlmodel import Session, select
import calendar

from src.models.recurrence import RecurrenceRule, RecurrenceRuleCreate
from src.models.todo import Task, TaskCreate


class RecurrenceService:
    """Service for managing recurring task generation."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_rule(
        self,
        task_id: str,
        rule_data: RecurrenceRuleCreate
    ) -> RecurrenceRule:
        """Create a recurrence rule for a task.
        
        Args:
            task_id: Task ID
            rule_data: Recurrence rule data
            
        Returns:
            Created RecurrenceRule instance
        """
        rule = RecurrenceRule(task_id=task_id, **rule_data.dict())
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule
    
    def get_rule_by_task(self, task_id: str) -> Optional[RecurrenceRule]:
        """Get recurrence rule for a task.
        
        Args:
            task_id: Task ID
            
        Returns:
            RecurrenceRule instance or None
        """
        rule = self.db.exec(
            select(RecurrenceRule).where(RecurrenceRule.task_id == task_id)
        ).first()
        return rule
    
    def delete_rule(self, task_id: str) -> bool:
        """Delete recurrence rule for a task.
        
        Args:
            task_id: Task ID
            
        Returns:
            True if deleted, False if not found
        """
        rule = self.get_rule_by_task(task_id)
        if not rule:
            return False
        
        self.db.delete(rule)
        self.db.commit()
        return True
    
    def get_due_recurring_tasks(self) -> List[Task]:
        """Get all recurring tasks that need to generate next instance.
        
        Returns:
            List of Task instances due for recurrence
        """
        now = datetime.utcnow()
        
        tasks = self.db.exec(
            select(Task)
            .join(RecurrenceRule)
            .where(
                Task.due_date <= now,
                Task.completed == True,
                Task.recurrence_rule_id.isnot(None),
                RecurrenceRule.end_date.is_(None) | (RecurrenceRule.end_date > now)
            )
        ).all()
        
        return tasks
    
    def generate_next_instance(self, task: Task) -> Optional[Task]:
        """Generate the next instance of a recurring task.
        
        Args:
            task: Task instance with recurrence rule
            
        Returns:
            New Task instance or None
        """
        rule = self.get_rule_by_task(task.id)
        if not rule:
            return None
        
        # Calculate next due date
        next_due_date = self._calculate_next_due_date(task.due_date, rule)
        
        if not next_due_date:
            return None
        
        # Check if we've passed the end date
        if rule.end_date and next_due_date > rule.end_date:
            return None
        
        # Create new task instance
        new_task = Task(
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            priority=task.priority,
            due_date=next_due_date,
            completed=False,
            recurrence_rule_id=task.recurrence_rule_id
        )
        
        self.db.add(new_task)
        self.db.commit()
        self.db.refresh(new_task)
        
        return new_task
    
    def _calculate_next_due_date(
        self,
        current_due_date: datetime,
        rule: RecurrenceRule
    ) -> Optional[datetime]:
        """Calculate the next due date based on recurrence rule.
        
        Args:
            current_due_date: Current due date
            rule: Recurrence rule
            
        Returns:
            Next due date or None if invalid
        """
        if rule.frequency == "DAILY":
            return current_due_date + timedelta(days=rule.interval)
        
        elif rule.frequency == "WEEKLY":
            # Add weeks
            return current_due_date + timedelta(weeks=rule.interval)
        
        elif rule.frequency == "MONTHLY":
            # Add months, handling edge cases
            month = current_due_date.month + rule.interval
            year = current_due_date.year
            
            while month > 12:
                month -= 12
                year += 1
            
            # Handle day overflow (e.g., Jan 31 -> Feb 28)
            day = rule.day_of_month or current_due_date.day
            last_day_of_month = calendar.monthrange(year, month)[1]
            day = min(day, last_day_of_month)
            
            return current_due_date.replace(year=year, month=month, day=day)
        
        elif rule.frequency == "YEARLY":
            # Add years
            year = current_due_date.year + rule.interval
            
            # Handle Feb 29 in non-leap years
            month = rule.month_of_year or current_due_date.month
            day = current_due_date.day
            
            if month == 2 and day == 29:
                if not calendar.isleap(year):
                    day = 28
            
            return current_due_date.replace(year=year, month=month, day=day)
        
        return None


def create_recurrence_service(db: Session) -> RecurrenceService:
    """Factory function to create RecurrenceService instance."""
    return RecurrenceService(db)
