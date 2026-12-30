from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class LLMResponse:
    text: str
    tool_calls: list[dict] = field(default_factory=list)


class LLMClient(Protocol):
    def complete(self, messages: list[dict], tools: list[dict] | None = None) -> LLMResponse: ...


class LLMOutputError(Exception):
    """The model kept giving answers that failed validation."""
