"""Dapr service for state management and pub/sub.

Provides integration with Dapr sidecar for distributed application runtime.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
import requests

logger = logging.getLogger(__name__)


class DaprService:
    """Service for interacting with Dapr sidecar."""
    
    def __init__(self):
        self.dapr_http_port = os.getenv("DAPR_HTTP_PORT", "3500")
        self.dapr_grpc_port = os.getenv("DAPR_GRPC_PORT", "50001")
        self.base_url = f"http://localhost:{self.dapr_http_port}"
        self.state_store_name = "statestore"
        self.pubsub_name = "pubsub"
        self.initialized = False
        
    def initialize(self) -> bool:
        """Check if Dapr sidecar is available.
        
        Returns:
            True if Dapr is available, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/v1.0/healthz", timeout=2)
            if response.status_code == 200:
                self.initialized = True
                logger.info("Dapr sidecar connected")
                return True
        except Exception as e:
            logger.warning(f"Dapr sidecar not available: {e}")
            self.initialized = False
        return False
    
    # State Management
    
    def save_state(self, store_name: str, key: str, value: Dict[str, Any]) -> bool:
        """Save state to Dapr state store.
        
        Args:
            store_name: State store name
            key: State key
            value: State value
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.post(
                f"{self.base_url}/v1.0/state/{store_name}",
                json=[{
                    "key": key,
                    "value": value
                }],
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            return response.status_code == 204 or response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
            return False
    
    def get_state(self, store_name: str, key: str) -> Optional[Dict[str, Any]]:
        """Get state from Dapr state store.
        
        Args:
            store_name: State store name
            key: State key
            
        Returns:
            State value or None if not found
        """
        try:
            response = requests.get(
                f"{self.base_url}/v1.0/state/{store_name}/{key}",
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Failed to get state: {e}")
            return None
    
    def delete_state(self, store_name: str, key: str) -> bool:
        """Delete state from Dapr state store.
        
        Args:
            store_name: State store name
            key: State key
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.delete(
                f"{self.base_url}/v1.0/state/{store_name}/{key}",
                timeout=5
            )
            return response.status_code == 204 or response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to delete state: {e}")
            return False
    
    # Pub/Sub
    
    def publish_event(
        self,
        pubsub_name: str,
        topic: str,
        data: Dict[str, Any],
        data_content_type: str = "application/json"
    ) -> bool:
        """Publish event to Dapr pub/sub.
        
        Args:
            pubsub_name: Pub/sub component name
            topic: Topic to publish to
            data: Event data
            data_content_type: Content type
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.post(
                f"{self.base_url}/v1.0/publish/{pubsub_name}/{topic}",
                json=data,
                headers={
                    "Content-Type": data_content_type
                },
                timeout=5
            )
            return response.status_code == 204 or response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to publish event: {e}")
            return False
    
    # Service Invocation
    
    def invoke_service(
        self,
        app_id: str,
        method: str,
        data: Optional[Dict[str, Any]] = None,
        http_verb: str = "POST"
    ) -> Optional[Any]:
        """Invoke another Dapr service.
        
        Args:
            app_id: Target service app ID
            method: Method to invoke
            data: Request data
            http_verb: HTTP method
            
        Returns:
            Response data or None
        """
        try:
            url = f"{self.base_url}/v1.0/invoke/{app_id}/method/{method}"
            
            if http_verb == "GET":
                response = requests.get(url, timeout=5)
            elif http_verb == "POST":
                response = requests.post(url, json=data, timeout=5)
            elif http_verb == "PUT":
                response = requests.put(url, json=data, timeout=5)
            elif http_verb == "DELETE":
                response = requests.delete(url, timeout=5)
            else:
                logger.error(f"Unsupported HTTP verb: {http_verb}")
                return None
            
            if response.status_code in [200, 201]:
                return response.json()
            return None
            
        except Exception as e:
            logger.error(f"Failed to invoke service: {e}")
            return None
    
    # Task-specific methods
    
    def save_task_state(self, task_id: str, task_data: Dict[str, Any]) -> bool:
        """Save task state to Dapr.
        
        Args:
            task_id: Task ID
            task_data: Task data
            
        Returns:
            True if successful
        """
        return self.save_state(self.state_store_name, f"task:{task_id}", task_data)
    
    def get_task_state(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task state from Dapr.
        
        Args:
            task_id: Task ID
            
        Returns:
            Task data or None
        """
        return self.get_state(self.state_store_name, f"task:{task_id}")
    
    def publish_task_event(self, event_type: str, event_data: Dict[str, Any]) -> bool:
        """Publish task event via Dapr pub/sub.
        
        Args:
            event_type: Event type (created, updated, deleted, completed)
            event_data: Event data
            
        Returns:
            True if successful
        """
        topic = f"task-{event_type.lower()}"
        return self.publish_event(self.pubsub_name, topic, event_data)


# Global instance
dapr_service = DaprService()


def get_dapr_service() -> DaprService:
    """Get or create Dapr service instance."""
    if not dapr_service.initialized:
        dapr_service.initialize()
    return dapr_service
