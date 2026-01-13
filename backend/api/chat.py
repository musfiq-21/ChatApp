from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from sqlalchemy.orm import Session
from backend.core.websocket import ConnectionManager
from backend.db.session import SessionLocal
from backend.models.message import Message

router = APIRouter()
manager = ConnectionManager()


@router.websocket("/ws/chat")
async def group_chat_ws(
    websocket: WebSocket,
    user_id: str = Query(...)
):
    await manager.connect(user_id, websocket)
    db: Session = SessionLocal()

    # Notify everyone that a user joined
    await manager.broadcast({
        "system": True,
        "message": f"{user_id} joined the chat"
    })

    try:
        while True:
            data = await websocket.receive_json()
            content = data["content"]

            # Save message
            msg = Message(
                sender_id=user_id,
                receiver_id="GROUP",
                content=content
            )
            db.add(msg)
            db.commit()

            # Broadcast message
            await manager.broadcast({
                "from": user_id,
                "content": content
            })

    except WebSocketDisconnect:
        manager.disconnect(user_id)

        # Notify everyone that user left
        await manager.broadcast({
            "system": True,
            "message": f"{user_id} left the chat"
        })
    finally:
        db.close()
