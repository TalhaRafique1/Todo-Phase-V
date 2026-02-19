"""WebSocket manager for real-time task synchronization.

Manages WebSocket connections and broadcasts task events to connected clients.
"""

import json
import logging
from typing import Dict, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""
    
    def __init__(self):
        # user_id -> set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # task_id -> set of user_ids subscribed to that task
        self.task_subscriptions: Dict[str, Set[str]] = {}
        # user_id -> set of task_ids subscribed to
        self.user_subscriptions: Dict[str, Set[str]] = {}
        
    async def connect(self, websocket: WebSocket, user_id: str) -> bool:
        """Accept and register a new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            user_id: Authenticated user ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            await websocket.accept()
            
            if user_id not in self.active_connections:
                self.active_connections[user_id] = set()
            
            self.active_connections[user_id].add(websocket)
            logger.info(f"WebSocket connected for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to accept WebSocket connection: {e}")
            return False
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        """Remove a WebSocket connection.
        
        Args:
            websocket: WebSocket connection to remove
            user_id: User ID associated with the connection
        """
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # Clean up empty sets
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        logger.info(f"WebSocket disconnected for user {user_id}")
    
    async def subscribe_to_task(self, user_id: str, task_id: str):
        """Subscribe a user to updates for a specific task.
        
        Args:
            user_id: User ID
            task_id: Task ID to subscribe to
        """
        if task_id not in self.task_subscriptions:
            self.task_subscriptions[task_id] = set()
        
        self.task_subscriptions[task_id].add(user_id)
        
        if user_id not in self.user_subscriptions:
            self.user_subscriptions[user_id] = set()
        
        self.user_subscriptions[user_id].add(task_id)
        
        logger.debug(f"User {user_id} subscribed to task {task_id}")
    
    async def unsubscribe_from_task(self, user_id: str, task_id: str):
        """Unsubscribe a user from updates for a specific task.
        
        Args:
            user_id: User ID
            task_id: Task ID to unsubscribe from
        """
        if task_id in self.task_subscriptions:
            self.task_subscriptions[task_id].discard(user_id)
        
        if user_id in self.user_subscriptions:
            self.user_subscriptions[user_id].discard(task_id)
        
        logger.debug(f"User {user_id} unsubscribed from task {task_id}")
    
    async def subscribe_to_all(self, user_id: str, task_ids: list):
        """Subscribe a user to multiple tasks.
        
        Args:
            user_id: User ID
            task_ids: List of task IDs to subscribe to
        """
        for task_id in task_ids:
            await self.subscribe_to_task(user_id, task_id)
    
    async def broadcast_to_task_subscribers(
        self,
        task_id: str,
        message: dict,
        exclude_user_id: Optional[str] = None
    ):
        """Broadcast a message to all users subscribed to a task.
        
        Args:
            task_id: Task ID
            message: Message to broadcast
            exclude_user_id: Optional user ID to exclude from broadcast
        """
        if task_id not in self.task_subscriptions:
            return
        
        message_json = json.dumps(message)
        subscribers = self.task_subscriptions[task_id]
        
        for user_id in subscribers:
            if exclude_user_id and user_id == exclude_user_id:
                continue
            
            await self.send_to_user(user_id, message_json)
    
    async def send_to_user(self, user_id: str, message: str):
        """Send a message to all connections for a user.
        
        Args:
            user_id: User ID
            message: Message to send
        """
        if user_id not in self.active_connections:
            return
        
        disconnected = []
        
        for websocket in self.active_connections[user_id]:
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(message)
                else:
                    disconnected.append(websocket)
            except Exception as e:
                logger.error(f"Failed to send message to user {user_id}: {e}")
                disconnected.append(websocket)
        
        # Clean up disconnected websockets
        for websocket in disconnected:
            self.disconnect(websocket, user_id)
    
    async def handle_message(
        self,
        websocket: WebSocket,
        user_id: str,
        message: dict
    ):
        """Handle incoming WebSocket message.
        
        Args:
            websocket: WebSocket connection
            user_id: User ID
            message: Received message
        """
        message_type = message.get("type")
        
        if message_type == "subscribe":
            task_ids = message.get("task_ids", [])
            await self.subscribe_to_all(user_id, task_ids)
            
        elif message_type == "subscribe_all":
            # Subscribe to all user's tasks (will be populated from DB)
            pass
            
        elif message_type == "unsubscribe":
            task_ids = message.get("task_ids", [])
            for task_id in task_ids:
                await self.unsubscribe_from_task(user_id, task_id)
                
        elif message_type == "ping":
            await websocket.send_text(json.dumps({"type": "pong"}))
    
    def get_connection_count(self, user_id: str) -> int:
        """Get number of active connections for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Number of connections
        """
        return len(self.active_connections.get(user_id, set()))


# Global connection manager instance
connection_manager = ConnectionManager()
