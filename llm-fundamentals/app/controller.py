from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response

from app.service import ChatService

router = APIRouter(prefix="/api/v1/chat")


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


@router.get("")
async def chat(
    query: str, chat_service: Annotated[ChatService, Depends(get_chat_service)]
) -> Response:
    # The body is already JSON, so pass it through without encoding it again.
    return Response(await chat_service.chat(query), media_type="application/json")
