from collections.abc import AsyncIterable
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.service import ChatService

router = APIRouter(prefix="/api/v1/ai")


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]


@router.get("")
async def chat(
    query: str, chat_service: ChatServiceDep, user: str | None = None
) -> dict[str, Any]:
    message = await chat_service.chat(query, user)
    return message.model_dump()


@router.get("/stream", response_class=EventSourceResponse)
async def stream(
    query: str, chat_service: ChatServiceDep, user: str | None = None
) -> AsyncIterable[ServerSentEvent]:
    async for text in chat_service.stream(query, user):
        yield ServerSentEvent(raw_data=text)
