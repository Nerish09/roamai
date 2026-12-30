import os

import httpx

from app.engine.errors import ServiceUnavailable
from app.llm.client import LLMResponse

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
TIMEOUT_S = 60  # local models on a laptop can take a while on the first call


class OllamaClient:
    def __init__(self, client: httpx.Client):
        self.client = client

    def complete(self, messages: list[dict], tools: list[dict] | None = None) -> LLMResponse:
        body = {"model": OLLAMA_MODEL, "messages": messages, "stream": False}
        if tools:
            body["tools"] = tools
        try:
            r = self.client.post(f"{OLLAMA_URL}/api/chat", json=body, timeout=TIMEOUT_S)
            r.raise_for_status()
            message = r.json()["message"]
        except (httpx.HTTPError, ValueError, KeyError) as e:
            raise ServiceUnavailable(f"Ollama failed: {e}") from e
        return LLMResponse(
            text=message.get("content", ""),
            tool_calls=[call["function"] for call in message.get("tool_calls", [])],
        )
