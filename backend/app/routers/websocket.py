"""WebSocket session stream endpoint."""

import uuid
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.websocket.manager import manager
from app.websocket.events import EventType, make_event

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/session/{session_id}")
async def websocket_session(session_id: uuid.UUID, ws: WebSocket):
    await manager.connect(session_id, ws)
    # Send a welcome ping
    await manager.emit(
        session_id,
        make_event(
            EventType.VOICE_STATE_CHANGED,
            session_id,
            {"state": "idle", "user_id": None},
        ),
    )
    try:
        while True:
            # Listen for client messages (e.g. approval confirmations, ping/pong)
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
                event_type = msg.get("event_type")
                if event_type == "ping":
                    await ws.send_text(json.dumps({"event_type": "pong"}))
                # Future: route other event types (e.g. approval confirmations) to services
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(session_id, ws)
