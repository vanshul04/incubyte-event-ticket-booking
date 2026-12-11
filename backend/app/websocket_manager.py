from fastapi import WebSocket
from typing import Dict, List
import json

class ConnectionManager:
    def __init__(self):
        # Maps event_id -> list of WebSocket connections
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, event_id: int, websocket: WebSocket):
        await websocket.accept()
        if event_id not in self.active_connections:
            self.active_connections[event_id] = []
        self.active_connections[event_id].append(websocket)

    def disconnect(self, event_id: int, websocket: WebSocket):
        if event_id in self.active_connections:
            if websocket in self.active_connections[event_id]:
                self.active_connections[event_id].remove(websocket)
            if not self.active_connections[event_id]:
                del self.active_connections[event_id]

    async def broadcast_to_event(self, event_id: int, data: dict):
        """Sends data to all clients watching a specific event."""
        if event_id in self.active_connections:
            # We iterate over a copy of the list because connections might be removed during iteration
            for connection in list(self.active_connections[event_id]):
                try:
                    await connection.send_json(data)
                except Exception:
                    # Remove dead connections
                    self.disconnect(event_id, connection)

manager = ConnectionManager()
