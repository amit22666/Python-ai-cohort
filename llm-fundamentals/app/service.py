import httpx

SYSTEM_PROMPT = "You are a Senior AI Architect. Answer user questions precisely."


class ChatService:
    def __init__(self, http_client: httpx.AsyncClient, api_key: str, model: str):
        self._http_client = http_client
        self._api_key = api_key
        self._model = model

    async def chat(self, query: str) -> str:
        """Call the chat completions API and return its raw JSON body."""
        response = await self._http_client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {self._api_key}"},
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": query},
                ],
            },
        )
        response.raise_for_status()
        return response.text
