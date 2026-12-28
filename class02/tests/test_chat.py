import pytest
from fastapi.testclient import TestClient
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import Settings, groq_chat_model, openai_chat_model
from app.controller import get_chat_service
from app.main import app
from app.service import ChatService, build_messages


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai")
    monkeypatch.setenv("GROQ_API_KEY", "test-groq")
    service = ChatService(
        openai_model=FakeListChatModel(responses=["Hi\nyou"]),
        groq_model=FakeListChatModel(responses=["from groq"]),
    )
    app.dependency_overrides[get_chat_service] = lambda: service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_chat_returns_full_message(client):
    response = client.get("/api/v1/ai", params={"query": "Hello"})
    assert response.status_code == 200
    assert response.json()["type"] == "ai"
    assert response.json()["content"] == "Hi\nyou"


def test_stream_sends_one_event_per_chunk(client):
    response = client.get("/api/v1/ai/stream", params={"query": "Hello"})
    assert response.headers["content-type"].startswith("text/event-stream")
    # The fake model streams one character at a time.
    events = response.text.removesuffix("\n\n").split("\n\n")
    assert events == ["data: H", "data: i", "data: \ndata: ", "data: y", "data: o", "data: u"]


def test_no_system_prompt_without_user():
    assert build_messages("Hello", None) == [HumanMessage("Hello")]


def test_system_prompt_is_filled_with_user():
    system, human = build_messages("Hello", "Dhruv")
    assert isinstance(system, SystemMessage)
    assert "Greet the user: Dhruv respectfully" in system.content
    assert human == HumanMessage("Hello")


def test_each_provider_gets_its_own_key_and_url():
    settings = Settings(
        _env_file=None, openai_api_key="test-openai", groq_api_key="test-groq"
    )
    openai, groq = openai_chat_model(settings), groq_chat_model(settings)
    assert openai.openai_api_key.get_secret_value() == "test-openai"
    assert groq.openai_api_key.get_secret_value() == "test-groq"
    assert groq.openai_api_base == "https://api.groq.com/openai/v1"
