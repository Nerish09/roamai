from typing import Literal

from pydantic import BaseModel, Field

from app.llm.client import LLMClient
from app.llm.prompts import PREFERENCES_PROMPT
from app.schemas.trip import Interest


class Preferences(BaseModel):
    interests: list[Interest] = Field(min_length=1, max_length=5)
    pace: Literal["relaxed", "balanced", "packed"]


def parse_preferences(text: str, llm: LLMClient) -> Preferences:
    messages = [
        {"role": "system", "content": PREFERENCES_PROMPT},
        {"role": "user", "content": text},
    ]
    reply = llm.complete(messages)
    return Preferences.model_validate_json(reply.text)
