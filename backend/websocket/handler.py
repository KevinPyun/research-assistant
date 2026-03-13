"""WebSocket handler for real-time agent conversation streaming."""

import json
from fastapi import WebSocket
from typing import Optional


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)

    def disconnect(self, websocket: WebSocket, session_id: str):
        if session_id in self.active_connections:
            self.active_connections[session_id] = [
                ws for ws in self.active_connections[session_id] if ws != websocket
            ]
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]

    async def send_agent_event(self, session_id: str, event: dict):
        """Broadcast an agent event to all connected clients for a session."""
        message = json.dumps(event, ensure_ascii=False)
        if session_id in self.active_connections:
            disconnected = []
            for ws in self.active_connections[session_id]:
                try:
                    await ws.send_text(message)
                except Exception:
                    disconnected.append(ws)
            for ws in disconnected:
                self.disconnect(ws, session_id)

    async def broadcast_all(self, event: dict):
        """Broadcast to all connected sessions (for dashboard)."""
        message = json.dumps(event, ensure_ascii=False)
        for session_id, connections in list(self.active_connections.items()):
            for ws in connections:
                try:
                    await ws.send_text(message)
                except Exception:
                    pass


manager = ConnectionManager()
