"""WebSocket connection manager for JARVIS session streams."""

import uuid
import json
from typing import Dict, Set
from fastapi import WebSocket
from app.websocket.events import JarvisEvent


class ConnectionManager:
    """Manages active WebSocket connections keyed by session_id."""

    def __init__(self):
        # session_id -> set of active WebSocket connections
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, session_id: uuid.UUID, ws: WebSocket) -> None:
        await ws.accept()
        key = str(session_id)
        if key not in self._connections:
            self._connections[key] = set()
        self._connections[key].add(ws)

    def disconnect(self, session_id: uuid.UUID, ws: WebSocket) -> None:
        key = str(session_id)
        if key in self._connections:
            self._connections[key].discard(ws)
            if not self._connections[key]:
                del self._connections[key]

    async def emit(self, session_id: uuid.UUID, event: JarvisEvent) -> None:
        key = str(session_id)
        stale = set()
        for ws in self._connections.get(key, set()):
            try:
                await ws.send_text(event.to_json())
            except Exception:
                stale.add(ws)
        for ws in stale:
            self.disconnect(session_id, ws)

    async def broadcast(self, event: JarvisEvent) -> None:
        """Emit to all active connections (use sparingly)."""
        for session_id_str in list(self._connections.keys()):
            await self.emit(uuid.UUID(session_id_str), event)

    def active_session_count(self) -> int:
        return len(self._connections)


# Singleton instance — imported by routers
manager = ConnectionManager()
