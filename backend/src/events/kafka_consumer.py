"""Kafka consumer service for consuming task events.

Implements consumer groups for real-time sync, audit logging, and notifications.
"""

import os
import json
import logging
from typing import Optional, Callable, Dict, Any, List
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from kafka.structs import TopicPartition

from .event_schema import CloudEvent

logger = logging.getLogger(__name__)


class KafkaConsumerService:
    """Service for consuming events from Kafka topics."""
    
    def __init__(self, consumer_group: str):
        self.bootstrap_servers = os.getenv(
            "KAFKA_BOOTSTRAP_SERVERS",
            "localhost:9092"
        )
        self.consumer_group = consumer_group
        self.consumer: Optional[KafkaConsumer] = None
        self.running = False
        self.event_handlers: Dict[str, Callable] = {}
        
    def initialize(self, topics: List[str]) -> bool:
        """Initialize Kafka consumer.
        
        Args:
            topics: List of Kafka topics to subscribe to
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.consumer = KafkaConsumer(
                *topics,
                bootstrap_servers=self.bootstrap_servers.split(","),
                group_id=self.consumer_group,
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                key_deserializer=lambda k: k.decode("utf-8") if k else None,
                auto_offset_reset="earliest",
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
                session_timeout_ms=30000,
                max_poll_records=100
            )
            logger.info(
                f"Kafka consumer initialized: group={self.consumer_group}, "
                f"topics={topics}"
            )
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
            return False
    
    def register_handler(self, event_type: str, handler: Callable):
        """Register an event handler for a specific event type.
        
        Args:
            event_type: Event type to handle (e.g., "TASK_CREATED")
            handler: Callback function to handle the event
        """
        self.event_handlers[event_type] = handler
        logger.debug(f"Registered handler for {event_type}")
    
    def poll(self, timeout_ms: int = 1000) -> int:
        """Poll for new messages and process them.
        
        Args:
            timeout_ms: Timeout in milliseconds
            
        Returns:
            Number of messages processed
        """
        if not self.consumer:
            return 0
        
        try:
            message_count = 0
            msg_pack = self.consumer.poll(timeout_ms=timeout_ms)
            
            for topic_partition, messages in msg_pack.items():
                for message in messages:
                    try:
                        event_data = message.value
                        event_type = event_data.get("type", "")
                        
                        # Extract short event type from URI
                        # e.g., "com.todo.task.created" -> "TASK_CREATED"
                        short_type = self._extract_event_type(event_type)
                        
                        handler = self.event_handlers.get(short_type)
                        if handler:
                            event = CloudEvent.from_dict(event_data)
                            handler(event)
                            message_count += 1
                        else:
                            logger.debug(f"No handler for event type: {short_type}")
                            
                    except Exception as e:
                        logger.error(f"Error processing message: {e}")
                        continue
                        
            return message_count
            
        except KafkaError as e:
            logger.error(f"Kafka error during poll: {e}")
            return 0
    
    def _extract_event_type(self, type_uri: str) -> str:
        """Extract short event type from URI.
        
        Examples:
            com.todo.task.created -> TASK_CREATED
            com.todo.task.updated -> TASK_UPDATED
        """
        type_map = {
            "com.todo.task.created": "TASK_CREATED",
            "com.todo.task.updated": "TASK_UPDATED",
            "com.todo.task.deleted": "TASK_DELETED",
            "com.todo.task.completed": "TASK_COMPLETED",
            "com.todo.task.recurred": "TASK_RECURRED"
        }
        return type_map.get(type_uri, type_uri.split(".")[-1].upper())
    
    def start_consuming(self, poll_interval_ms: int = 100):
        """Start consuming events in a loop.
        
        Args:
            poll_interval_ms: Interval between polls in milliseconds
        """
        self.running = True
        logger.info(f"Starting Kafka consumer for group: {self.consumer_group}")
        
        try:
            while self.running:
                self.poll(timeout_ms=poll_interval_ms)
        except KeyboardInterrupt:
            logger.info("Received interrupt, stopping consumer...")
        finally:
            self.stop_consuming()
    
    def stop_consuming(self):
        """Stop the consumer loop."""
        self.running = False
        if self.consumer:
            self.consumer.close()
            logger.info("Kafka consumer closed")


# Consumer group instances
realtime_sync_consumer: Optional[KafkaConsumerService] = None
audit_log_consumer: Optional[KafkaConsumerService] = None
notification_consumer: Optional[KafkaConsumerService] = None


def get_realtime_sync_consumer() -> KafkaConsumerService:
    """Get or create real-time sync consumer."""
    global realtime_sync_consumer
    if not realtime_sync_consumer:
        realtime_sync_consumer = KafkaConsumerService("realtime-sync")
    return realtime_sync_consumer


def get_audit_log_consumer() -> KafkaConsumerService:
    """Get or create audit log consumer."""
    global audit_log_consumer
    if not audit_log_consumer:
        audit_log_consumer = KafkaConsumerService("audit-log")
    return audit_log_consumer


def get_notification_consumer() -> KafkaConsumerService:
    """Get or create notification consumer."""
    global notification_consumer
    if not notification_consumer:
        notification_consumer = KafkaConsumerService("notifications")
    return notification_consumer
