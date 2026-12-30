import pytest

from app.llm.client import LLMOutputError, LLMResponse
from app.llm.preferences import parse_preferences


class FakeLLMClient:
    """Returns scripted replies in order and records what it was sent."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def complete(self, messages, tools=None):
        self.calls.append(messages)
        return LLMResponse(text=self.replies.pop(0))


def test_parse_preferences_valid():
    llm = FakeLLMClient(['{"interests": ["food", "architecture"], "pace": "relaxed"}'])

    prefs = parse_preferences("we love deep dish and old buildings, not too rushed", llm)

    assert prefs.interests == ["food", "architecture"]
    assert prefs.pace == "relaxed"
    assert "deep dish" in llm.calls[0][-1]["content"]


def test_bad_reply_retries_once_with_the_error():
    llm = FakeLLMClient(["Sure! Here you go", '{"interests": ["nature"], "pace": "packed"}'])

    prefs = parse_preferences("hiking all day, every day", llm)

    assert prefs.interests == ["nature"]
    assert len(llm.calls) == 2
    assert "invalid" in llm.calls[1][-1]["content"].lower()


def test_invalid_json_retries_once_then_errors():
    llm = FakeLLMClient(["not json", '{"interests": ["shopping"], "pace": "relaxed"}'])

    with pytest.raises(LLMOutputError):
        parse_preferences("we just want malls", llm)
    assert len(llm.calls) == 2
