"""Read prerecorded LLM demo results without contacting a model provider."""

import json
from functools import lru_cache
from hashlib import sha256
from typing import Any

from ...config import RESOURCES_PATH


@lru_cache(maxsize=2)
def _responses(kind: str) -> dict[str, Any]:
    if kind not in {"chart", "infographic"}:
        raise ValueError("Unsupported LLM demo kind")
    path = RESOURCES_PATH / "llm" / f"{kind}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def prerecorded_response(kind: str, prompt: str) -> Any:
    """Return the result for an exact, localized demo prompt."""
    key = sha256(prompt.strip().encode("utf-8")).hexdigest()
    try:
        return _responses(kind)[key]
    except KeyError as error:
        raise ValueError("This demo only supports its predefined prompts") from error


__all__ = ["prerecorded_response"]
