"""
WebSocket endpoints for real-time updates - Version 1.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from typing import Optional
import logging

from ..websocket_manager import manager
from ..auth import get_current_user_from_token


router = APIRouter(prefix="/api/v1", tags=["WebSocket v1"])

logger = logging.getLogger(__name__)


@router.websocket("/ws/ocr")
async def websocket_ocr_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time OCR progress updates.
    
    **Authentication:** Pass JWT token as query parameter
    
    **Connection:** ws://localhost:8000/api/v1/ws/ocr?token=YOUR_JWT_TOKEN
    
    **Messages received:**
    ```json
    {
      "type": "progress",
      "progress": 25,
      "message": "OCR complete..."
    }
    
    {
      "type": "complete",
      "result": {...}
    }
    
    {
      "type": "error",
      "error": "Error message"
    }
    ```
    
    **Messages to send:**
    ```json
    {
      "client_id": "unique-client-id"
    }
    ```
    """
    # Authenticate user
    try:
        user = await get_current_user_from_token(token) if token else None
    except:
        await websocket.close(code=1008, reason="Authentication failed")
        return
    
    if not user:
        await websocket.close(code=1008, reason="Authentication required")
        return
    
    # Accept connection (authentication passed)
    client_id = None
    
    try:
        await websocket.accept()
        logger.info(f"WebSocket connection accepted for user: {user.user_id[:8]}...")
        
        # Wait for client to send their ID
        data = await websocket.receive_json()
        client_id = data.get("client_id")
        
        if not client_id:
            await websocket.close(code=1003, reason="Client ID required")
            return
        
        # Register connection
        await manager.connect(websocket, client_id)
        
        # Send confirmation
        await manager.send_message(client_id, {
            "type": "connected",
            "client_id": client_id,
            "message": "WebSocket connected successfully"
        })
        
        # Keep connection alive and listen for messages
        while True:
            # Receive messages from client (if any)
            try:
                message = await websocket.receive_text()
                # Client can send heartbeat or other messages
                if message == "ping":
                    await websocket.send_text("pong")
            except WebSocketDisconnect:
                break
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {client_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if client_id:
            manager.disconnect(client_id)


@router.get("/ws/status")
async def websocket_status():
    """
    Get WebSocket server status.
    
    Returns number of active connections.
    """
    return {
        "active_connections": manager.get_connection_count(),
        "status": "operational"
    }

