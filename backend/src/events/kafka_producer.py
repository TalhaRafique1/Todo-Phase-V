"""Kafka producer service for publishing task events.

Provides reliable event publishing with retry logic and error handling.
"""

import os
import json
import logging
from typing import Optional, Dict, Any
from kafka import KafkaProducer
from kafka.errors import KafkaError

from .event_schema import CloudEvent, create_task_event

logger = logging.getLogger(__name__)


class KafkaProducerService:
    """Service for publishing events to Kafka topics."""
    
    def __init__(self):
        self.bootstrap_servers = os.getenv(
            "KAFKA_BOOTSTRAP_SERVERS", 
            "localhost:9092"
        )
        self.producer = None
        self.initialized = False
        
    def initialize(self) -> bool:
        """Initialize Kafka producer.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers.split(","),
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                key_serializer=lambda k: k.encode("utf-8") if k else None,
                acks="all",  # Wait for all replicas to acknowledge
                retries=3,
                retry_backoff_ms=100,
                max_in_flight_requests_per_connection=1,  # Ensure ordering
                enable_idempotence=True  # Prevent duplicate messages
            )
            self.initialized = True
            logger.info(f"Kafka producer initialized: {self.bootstrap_servers}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            self.initialized = False
            return False
    
    def publish_event(
        self,
        topic: str,
        event: CloudEvent,
        partition_key: Optional[str] = None
    ) -> bool:
        """Publish an event to Kafka.
        
        Args:
            topic: Kafka topic name
            event: CloudEvent to publish
            partition_key: Key for partitioning (usually user_id for ordering)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.initialized:
            if not self.initialize():
                return False
        
        try:
            event_dict = event.to_dict()
            
            # Send message
            future = self.producer.send(
                topic,
                value=event_dict,
                key=partition_key
            )
            
            # Block for 'synchronous' sends with timeout
            record_metadata = future.get(timeout=10)
            
            logger.debug(
                f"Event published: topic={record_metadata.topic}, "
                f"partition={record_metadata.partition}, "
                f"offset={record_metadata.offset}"
            )
            
            return True
            
        except KafkaError as e:
            logger.error(f"Failed to publish event to {topic}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error publishing event: {e}")
            return False
    
    def publish_task_created(
        self,
        task_id: str,
        user_id: str,
        task_data: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_CREATED event."""
        event = create_task_event(
            event_type="TASK_CREATED",
            task_id=task_id,
            user_id=user_id,
            before_state=None,
            after_state=task_data,
            correlation_id=correlation_id
        )
        return self.publish_event("task-created", event, partition_key=user_id)
    
    def publish_task_updated(
        self,
        task_id: str,
        user_id: str,
        before_state: Dict[str, Any],
        after_state: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_UPDATED event."""
        event = create_task_event(
            event_type="TASK_UPDATED",
            task_id=task_id,
            user_id=user_id,
            before_state=before_state,
            after_state=after_state,
            correlation_id=correlation_id
        )
        return self.publish_event("task-updated", event, partition_key=user_id)
    
    def publish_task_deleted(
        self,
        task_id: str,
        user_id: str,
        before_state: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> bool:
        """Publish TASK_DELETED event."""
        event = create_task_event(
            event_type="TASK_DELETED",
            task_id=task_id,
            user_id=user_id,
            before_state=before_state,
            after_state=None,
            correlation_id=correlation_id
        )
        return self.publish_event("task-deleted", event, partition_key=user_id)
    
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
        event = create_task_event(
            event_type="TASK_COMPLETED",
            task_id=task_id,
            user_id=user_id,
            before_state=before_state,
            after_state=after_state,
            correlation_id=correlation_id,
            metadata={"recurrence": recurrence_info} if recurrence_info else None
        )
        return self.publish_event("task-completed", event, partition_key=user_id)
    
    def flush(self):
        """Flush any pending messages."""
        if self.producer:
            self.producer.flush()
    
    def close(self):
        """Close the Kafka producer."""
        if self.producer:
            self.producer.close()
            logger.info("Kafka producer closed")


# Global instance
kafka_producer_service = KafkaProducerService()
