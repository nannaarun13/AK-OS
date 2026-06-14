"""
Simple WebSocket server for real-time sync and event notifications.
"""

from typing import List
from fastapi import WebSocket, WebSocketDisconnect

try:
    from core.event_bus import EventTypes, emit_event
    from core.logger import logger
except ImportError:
    from event_bus import EventTypes, emit_event
    from logger import logger

active_connections: List[WebSocket] = []

async def connect_websocket(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    logger.info("WebSocket connected")
    emit_event(EventTypes.SYSTEM, "websocket", {"status": "connected"})

async def disconnect_websocket(websocket: WebSocket):
    if websocket in active_connections:
        active_connections.remove(websocket)
    logger.info("WebSocket disconnected")
    emit_event(EventTypes.SYSTEM, "websocket", {"status": "disconnected"})

async def broadcast_message(message: dict):
    for connection in list(active_connections):
        try:
            await connection.send_json(message)
        except Exception as exc:
            logger.error(f"WebSocket broadcast failed: {exc}")
            await disconnect_websocket(connection)

async def websocket_endpoint(websocket: WebSocket):
    await connect_websocket(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            else:
                await websocket.send_json({"type": "ack", "payload": data})
    except WebSocketDisconnect:
        await disconnect_websocket(websocket)
    except Exception as exc:
        logger.error(f"WebSocket connection error: {exc}")
        await disconnect_websocket(websocket)
