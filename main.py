from fastapi import FastAPI
from backend.api.chat import router as chat_router
from backend.db.base import Base
from backend.db.session import engine

app = FastAPI(title="WebSocket Learning Project")

Base.metadata.create_all(bind=engine)

app.include_router(chat_router)
