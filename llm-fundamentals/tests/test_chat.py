import json

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import LLM_BASE_URL, Settings
from app.controller import get_chat_service
from app.main import app
from app.service import ChatService


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def use_fake_llm(handler):
    http_client = httpx.AsyncClient(
        base_url=LLM_BASE_URL, transport=httpx.MockTransport(handler)
    )
    service = ChatService(http_client, "test-key", "test-model")
    app.dependency_overrides[get_chat_service] = lambda: service


def test_sends_request_and_returns_raw_response(client):
    sent = []
    body = {"choices": [{"message": {"role": "assistant", "content": "Hello"}}]}

    def handler(request):
        sent.append(request)
        return httpx.Response(200, json=body)

    use_fake_llm(handler)
    response = client.get("/api/v1/chat", params={"query": "Hi"})

    assert response.status_code == 200
    assert response.json() == body
    assert str(sent[0].url) == "https://api.groq.com/openai/v1/chat/completions"
    assert sent[0].headers["Authorization"] == "Bearer test-key"
    payload = json.loads(sent[0].content)
    assert payload["model"] == "test-model"
    assert [m["role"] for m in payload["messages"]] == ["system", "user"]
    assert payload["messages"][1]["content"] == "Hi"


def test_llm_error_is_raised(client):
    use_fake_llm(lambda request: httpx.Response(401))
    with pytest.raises(httpx.HTTPStatusError):
        client.get("/api/v1/chat", params={"query": "Hi"})


def test_query_is_required(client):
    assert client.get("/api/v1/chat").status_code == 422


def test_missing_settings_are_rejected(monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
