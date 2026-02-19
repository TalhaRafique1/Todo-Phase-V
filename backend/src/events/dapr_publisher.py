"""Dapr event publisher - Alternative to direct Kafka publishing."""

import logging
from typing import Dict, Any, Optional

from .dapr_service import get_dapr_service, DaprService
from .event_schema import CloudEvent, create_task_event

logger = logging.getLogger(__name__)


class DaprEventPublisher:
    """Publish events via Dapr pub/sub."""
    
    def __init__(self):
        self.dapr: Optional[DaprService] = None
        
    def initialize(self) -> bool:
        """Initialize Dapr connection."""
        self.dapr = get_dapr_service()
        return self.dapr.initialized
    
    def publish(
        self,
        event_type: str,
        task_id: str,
        user_id: str,
        before_state: Optional[Dict[str, Any]] = None,
        after_state: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Publish task event via Dapr.
        
        Args:
            event_type: Event type
            task_id: Task ID
            user_id: User ID
            before_state: State before change
            after_state: State after change
            correlation_id: Correlation ID
            metadata: Additional metadata
            
        Returns:
            True if successful
        """
        if not self.dapr or not self.dapr.initialized:
            logger.warning("Dapr not initialized, falling back to direct Kafka")
            return False
        
        try:
            # Create CloudEvent
            event = create_task_event(
                event_type=event_type,
                task_id=task_id,
                user_id=user_id,
                before_state=before_state,
                after_state=after_state,
                correlation_id=correlation_id,
                metadata=metadata
            )
            
            # Extract topic from event type
            # e.g., "com.todo.task.created" -> "task-created"
            topic_map = {
                "com.todo.task.created": "task-created",
                "com.todo.task.updated": "task-updated",
                "com.todo.task.deleted": "task-deleted",
                "com.todo.task.completed": "task-completed",
                "com.todo.task.recurred": "task-recurred"
            }
            
            topic = topic_map.get(event.type, "task-events")
            
            # Publish via Dapr
            success = self.dapr.publish_event(
                pubsub_name=self.dapr.pubsub_name,
                topic=topic,
                data=event.to_dict()
            )
            
            if success:
                logger.debug(f"Published event {event.id} to topic {topic} via Dapr")
            else:
                logger.error(f"Failed to publish event to topic {topic} via Dapr")
            
            return success
            
        except Exception as e:
            logger.error(f"Error publishing event via Dapr: {e}", exc_info=True)
            return False
    
    def publish_task_created(
        self,
        task_id: str,
        user_id: str,
        task_data: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_CREATED event."""
        return self.publish(
            event_type="TASK_CREATED",
            task_id=task_id,
            user_id=user_id,
            before_state=None,
            after_state=task_data,
            correlation_id=correlation_id
        )
    
    def publish_task_updated(
        self,
        task_id: str,
        user_id: str,
        before_state: Dict[str, Any],
        after_state: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_UPDATED event."""
        return self.publish(
            event_type="TASK_UPDATED",
            task_id=task_id,
            user_id=user_id,
            before_state=before_state,
            after_state=after_state,
            correlation_id=correlation_id
        )
    
    def publish_task_deleted(
        self,
        task_id: str,
        user_id: str,
        before_state: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_DELETED event."""
        return self.publish(
            event_type="TASK_DELETED",
            task_id=task_id,
            user_id=user_id,
            before_state=before_state,
            after_state=None,
            correlation_id=correlation_id
        )
    
    def publish_task_completed(
        self,
        task_id: str,
        user_id: str,
        before_state: Dict[str, Any],
        after_state: Dict[str, Any],
        recurrence_info: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_COMPLETED event."""
        return self.publish(
            event_type="TASK_COMPLETED",
            task_id=task_id,
            user_id=user_id,
            before_state=before_state,
            after_state=after_state,
            correlation_id=correlation_id,
            metadata={"recurrence": recurrence_info} if recurrence_info else None
        )


# Global instance
dapr_event_publisher = DaprEventPublisher()
