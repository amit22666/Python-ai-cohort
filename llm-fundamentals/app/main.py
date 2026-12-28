from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.config import LLM_BASE_URL, Settings
from app.controller import router
from app.service import ChatService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    # LLM answers can take much longer than httpx's default 5 second timeout.
    async with httpx.AsyncClient(base_url=LLM_BASE_URL, timeout=60) as http_client:
        app.state.chat_service = ChatService(
            http_client, settings.api_key, settings.llm_model
        )
        yield


app = FastAPI(title="llm-fundamentals", lifespan=lifespan)
app.include_router(router)
