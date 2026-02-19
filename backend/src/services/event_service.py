"""Event service for audit log persistence and event querying."""

from typing import List, Optional, Dict, Any
from sqlmodel import Session, select
from datetime import datetime

from src.models.event import TaskEvent, TaskEventCreate, TaskEventFilter
from src.events.kafka_producer import kafka_producer_service
from src.events.event_schema import create_task_event


class EventService:
    """Service for managing task events and audit logs."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_event(self, event_data: TaskEventCreate) -> TaskEvent:
        """Create and persist a task event.
        
        Args:
            event_data: Event data to create
            
        Returns:
            Created TaskEvent instance
        """
        event = TaskEvent(**event_data.dict())
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
    
    def get_events_by_task(
        self,
        task_id: str,
        user_id: str,
        filters: Optional[TaskEventFilter] = None
    ) -> List[TaskEvent]:
        """Get all events for a specific task.
        
        Args:
            task_id: Task ID to filter by
            user_id: User ID for authorization
            filters: Optional filters
            
        Returns:
            List of TaskEvent instances
        """
        statement = select(TaskEvent).where(
            TaskEvent.task_id == task_id,
            TaskEvent.user_id == user_id
        )
        
        if filters:
            if filters.event_type:
                statement = statement.where(TaskEvent.event_type == filters.event_type)
            if filters.from_date:
                statement = statement.where(TaskEvent.occurred_at >= filters.from_date)
            if filters.to_date:
                statement = statement.where(TaskEvent.occurred_at <= filters.to_date)
        
        statement = statement.order_by(TaskEvent.occurred_at.desc())
        events = self.db.exec(statement).all()
        return events
    
    def get_events_by_user(
        self,
        user_id: str,
        limit: int = 100,
        offset: int = 0
    ) -> List[TaskEvent]:
        """Get events for a user across all tasks.
        
        Args:
            user_id: User ID to filter by
            limit: Maximum number of events to return
            offset: Offset for pagination
            
        Returns:
            List of TaskEvent instances
        """
        statement = (
            select(TaskEvent)
            .where(TaskEvent.user_id == user_id)
            .order_by(TaskEvent.occurred_at.desc())
            .offset(offset)
            .limit(limit)
        )
        events = self.db.exec(statement).all()
        return events
    
    def publish_and_persist_event(
        self,
        event_type: str,
        task_id: str,
        user_id: str,
        before_state: Optional[Dict[str, Any]] = None,
        after_state: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[TaskEvent]:
        """Publish event to Kafka and persist to database.
        
        Args:
            event_type: Type of event
            task_id: Task ID
            user_id: User ID
            before_state: State before change
            after_state: State after change
            correlation_id: Correlation ID for tracing
            metadata: Additional metadata
            
        Returns:
            Created TaskEvent or None if failed
        """
        # Generate correlation ID if not provided
        if not correlation_id:
            correlation_id = str(correlation_id.uuid4())
        
        # Create event data
        event_data = TaskEventCreate(
            task_id=task_id,
            user_id=user_id,
            event_type=event_type,
            correlation_id=correlation_id,
            before_state=before_state,
            after_state=after_state,
            metadata=metadata
        )
        
        # Persist to database
        event = self.create_event(event_data)
        
        # Publish to Kafka (non-blocking)
        try:
            kafka_event = create_task_event(
                event_type=event_type,
                task_id=task_id,
                user_id=user_id,
                before_state=before_state,
                after_state=after_state,
                correlation_id=correlation_id,
                metadata=metadata
            )
            
            topic = f"task-{event_type.lower().replace('_', '-')}"
            kafka_producer_service.publish_event(
                topic=topic,
                event=kafka_event,
                partition_key=user_id
            )
        except Exception as e:
            # Log error but don't fail the operation
            # Event is already persisted in database
            from src.utils.logger import get_logger
            logger = get_logger(__name__)
            logger.error(f"Failed to publish event to Kafka: {e}")
        
        return event


def create_event_service(db: Session) -> EventService:
    """Factory function to create EventService instance."""
    return EventService(db)
