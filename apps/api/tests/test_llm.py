from app.llm.client import LLMResponse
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
