import json

import httpx
import pytest

from app.engine.errors import ServiceUnavailable
from app.llm.ollama import OllamaClient


def test_ollama_client_sends_chat_and_reads_reply():
    sent = {}

    def handler(request):
        sent.update(json.loads(request.content))
        return httpx.Response(200, json={"message": {
            "role": "assistant", "content": "hi",
            "tool_calls": [{"function": {"name": "remove_stop", "arguments": {"stop_id": 3}}}]}})

    llm = OllamaClient(httpx.Client(transport=httpx.MockTransport(handler)))
    reply = llm.complete([{"role": "user", "content": "yo"}], tools=[{"type": "function"}])

    assert reply.text == "hi"
    assert reply.tool_calls == [{"name": "remove_stop", "arguments": {"stop_id": 3}}]
    assert sent["model"] == "llama3.2"
    assert sent["stream"] is False
    assert sent["tools"] == [{"type": "function"}]


def test_ollama_down_raises_service_unavailable():
    def handler(request):
        raise httpx.ConnectError("connection refused")

    llm = OllamaClient(httpx.Client(transport=httpx.MockTransport(handler)))
    with pytest.raises(ServiceUnavailable):
        llm.complete([{"role": "user", "content": "yo"}])
