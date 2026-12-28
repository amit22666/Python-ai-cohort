from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import Settings, groq_chat_model, openai_chat_model
from app.controller import router
from app.service import ChatService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    app.state.chat_service = ChatService(
        openai_chat_model(settings), groq_chat_model(settings)
    )
    yield


app = FastAPI(title="class02", lifespan=lifespan)
app.include_router(router)
