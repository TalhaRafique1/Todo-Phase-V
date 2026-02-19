"""CloudEvents schema definitions for task events.

Implements CloudEvents 1.0 specification for interoperable event formatting.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import uuid4
import json


class CloudEvent:
    """CloudEvents 1.0 envelope for task events."""
    
    def __init__(
        self,
        event_type: str,
        source: str,
        subject: str,
        data: Dict[str, Any],
        correlation_id: Optional[str] = None,
        user_id: Optional[str] = None
    ):
        self.specversion = "1.0"
        self.type = event_type
        self.source = source
        self.id = str(uuid4())
        self.time = datetime.utcnow().isoformat() + "Z"
        self.subject = subject
        self.datacontenttype = "application/json"
        self.dataschema = f"https://todo.app/schemas/{event_type.split('.')[-1]}-v1.json"
        self.data = data
        self.correlation_id = correlation_id or str(uuid4())
        self.user_id = user_id
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Kafka publishing."""
        return {
            "specversion": self.specversion,
            "type": self.type,
            "source": self.source,
            "id": self.id,
            "time": self.time,
            "subject": self.subject,
            "datacontenttype": self.datacontenttype,
            "dataschema": self.dataschema,
            "data": self.data,
            "correlation_id": self.correlation_id,
            "user_id": self.user_id
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CloudEvent":
        """Create CloudEvent from dictionary."""
        event = cls(
            event_type=data.get("type", ""),
            source=data.get("source", ""),
            subject=data.get("subject", ""),
            data=data.get("data", {}),
            correlation_id=data.get("correlation_id"),
            user_id=data.get("user_id")
        )
        event.specversion = data.get("specversion", "1.0")
        event.id = data.get("id", str(uuid4()))
        event.time = data.get("time", datetime.utcnow().isoformat() + "Z")
        event.datacontenttype = data.get("datacontenttype", "application/json")
        event.dataschema = data.get("dataschema", "")
        return event


# Event type constants
EVENT_TYPES = {
    "TASK_CREATED": "com.todo.task.created",
    "TASK_UPDATED": "com.todo.task.updated",
    "TASK_DELETED": "com.todo.task.deleted",
    "TASK_COMPLETED": "com.todo.task.completed",
    "TASK_RECURRED": "com.todo.task.recurred"
}


def create_task_event(
    event_type: str,
    task_id: str,
    user_id: str,
    before_state: Optional[Dict[str, Any]] = None,
    after_state: Optional[Dict[str, Any]] = None,
    correlation_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> CloudEvent:
    """Create a task event with CloudEvents envelope.
    
    Args:
        event_type: One of TASK_CREATED, TASK_UPDATED, etc.
        task_id: ID of the task
        user_id: ID of the user who performed the action
        before_state: State before the change (for UPDATE/COMPLETE/DELETE)
        after_state: State after the change (for CREATE/UPDATE/COMPLETE)
        correlation_id: Correlation ID for tracing related events
        metadata: Additional metadata
        
    Returns:
        CloudEvent instance
    """
    type_uri = EVENT_TYPES.get(event_type, f"com.todo.task.{event_type.lower()}")
    
    data = {
        "task_id": task_id,
        "user_id": user_id,
        "action": event_type.lower().replace("_", ""),
        "before": before_state,
        "after": after_state
    }
    
    if metadata:
        data["metadata"] = metadata
    
    # Add recurrence info if applicable
    if event_type == "TASK_RECURRED" and after_state:
        data["recurrence"] = {
            "is_recurring": True,
            "new_task_id": after_state.get("id"),
            "new_task": after_state
        }
    
    return CloudEvent(
        event_type=type_uri,
        source="/api/tasks",
        subject=task_id,
        data=data,
        correlation_id=correlation_id,
        user_id=user_id
    )
