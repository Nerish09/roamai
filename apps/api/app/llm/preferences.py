from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from app.llm.client import LLMClient, LLMOutputError
from app.llm.prompts import PREFERENCES_PROMPT
from app.schemas.trip import Interest

MAX_ATTEMPTS = 2


class Preferences(BaseModel):
    interests: list[Interest] = Field(min_length=1, max_length=5)
    pace: Literal["relaxed", "balanced", "packed"]


def parse_preferences(text: str, llm: LLMClient) -> Preferences:
    messages = [
        {"role": "system", "content": PREFERENCES_PROMPT},
        {"role": "user", "content": text},
    ]
    for _ in range(MAX_ATTEMPTS):
        reply = llm.complete(messages)
        try:
            return Preferences.model_validate_json(reply.text)
        except ValidationError as e:
            error = e
            # show the model its own answer and what was wrong, so the retry can fix it
            messages = messages + [
                {"role": "assistant", "content": reply.text},
                {"role": "user", "content": f"That reply was invalid: {e.errors(include_url=False)}. "
                                            "Reply with only the JSON."},
            ]
    raise LLMOutputError(f"Model gave invalid preferences {MAX_ATTEMPTS} times: {error}")
