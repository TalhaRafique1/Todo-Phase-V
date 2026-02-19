"""WebSocket API endpoint for real-time task updates."""

import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from fastapi.security import HTTPBearer

from src.middleware.auth import decode_token
from src.services.websocket_manager import connection_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/{user_id}/ws", tags=["websocket"])

security = HTTPBearer(auto_error=False)


@router.websocket("/tasks")
async def websocket_tasks(
    websocket: WebSocket,
    user_id: str,
    token: str = Query(None, description="JWT token for authentication")
):
    """WebSocket endpoint for real-time task updates.
    
    Clients connect here to receive real-time updates when their tasks change.
    Authentication is done via JWT token in query parameter.
    """
    # Authenticate user from token
    if not token:
        await websocket.close(code=4001, reason="Missing authentication token")
        return
    
    try:
        payload = decode_token(token)
        token_user_id = payload.get("sub")
        
        if not token_user_id or token_user_id != user_id:
            await websocket.close(code=4003, reason="Invalid or mismatched user ID")
            return
            
    except Exception as e:
        logger.error(f"Token validation failed: {e}")
        await websocket.close(code=4002, reason="Invalid token")
        return
    
    # Connect WebSocket
    connected = await connection_manager.connect(websocket, user_id)
    if not connected:
        await websocket.close(code=4004, reason="Failed to establish connection")
        return
    
    try:
        while True:
            # Wait for messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle message
            await connection_manager.handle_message(websocket, user_id, message)
            
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        connection_manager.disconnect(websocket, user_id)
        try:
            await websocket.close(code=4005, reason="Internal error")
        except:
            pass
