"""
WebSocket connection manager for real-time updates.

Provides real-time progress updates for OCR processing.
"""

from typing import Dict
from fastapi import WebSocket, WebSocketDisconnect
import logging
import json


logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept and store WebSocket connection."""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"WebSocket connected: {client_id}")
    
    def disconnect(self, client_id: str):
        """Remove WebSocket connection."""
        if client_id in self.active_connections:
            self.active_connections.pop(client_id)
            logger.info(f"WebSocket disconnected: {client_id}")
    
    async def send_message(self, client_id: str, message: dict):
        """Send message to specific client."""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e:
                logger.error(f"Failed to send message to {client_id}: {e}")
                self.disconnect(client_id)
    
    async def send_progress(self, client_id: str, progress: int, message: str):
        """Send progress update to client."""
        await self.send_message(client_id, {
            "type": "progress",
            "progress": progress,
            "message": message
        })
    
    async def send_error(self, client_id: str, error: str):
        """Send error message to client."""
        await self.send_message(client_id, {
            "type": "error",
            "error": error
        })
    
    async def send_complete(self, client_id: str, result: dict):
        """Send completion message with results."""
        await self.send_message(client_id, {
            "type": "complete",
            "result": result
        })
    
    def get_connection_count(self) -> int:
        """Get number of active connections."""
        return len(self.active_connections)
    
    def is_connected(self, client_id: str) -> bool:
        """Check if client is connected."""
        return client_id in self.active_connections


# Global connection manager instance
manager = ConnectionManager()

