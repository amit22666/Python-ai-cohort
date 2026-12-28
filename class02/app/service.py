import logging
from collections.abc import AsyncIterator
from pathlib import Path

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.prompts import SystemMessagePromptTemplate

log = logging.getLogger(__name__)

SYSTEM_PROMPT = SystemMessagePromptTemplate.from_template(
    (Path(__file__).parent / "prompts" / "system-prompt.txt").read_text(encoding="utf-8")
)


def build_messages(query: str, user: str | None) -> list[BaseMessage]:
    """The user message, preceded by the system prompt when a user name is given."""
    messages: list[BaseMessage] = [HumanMessage(query)]
    if user:
        messages.insert(0, SYSTEM_PROMPT.format(user=user))
    return messages


class ChatService:
    def __init__(self, openai_model: BaseChatModel, groq_model: BaseChatModel):
        self._openai_model = openai_model
        self._groq_model = groq_model

    async def chat(self, query: str, user: str | None = None) -> AIMessage:
        try:
            # To use Groq, change _openai_model to _groq_model here and in stream().
            return await self._openai_model.ainvoke(build_messages(query, user))
        except Exception:
            log.exception("Chat call failed")
            raise

    async def stream(self, query: str, user: str | None = None) -> AsyncIterator[str]:
        async for chunk in self._openai_model.astream(build_messages(query, user)):
            # Some chunks carry only metadata such as token usage.
            if chunk.text:
                yield chunk.text
