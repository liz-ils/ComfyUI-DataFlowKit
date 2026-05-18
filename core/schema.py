"""Pydantic v2 schema validation for batch data."""

from pydantic import BaseModel


class BatchItem(BaseModel):
    """Schema for a single batch item."""

    prompt: str
    negative_prompt: str | None = None
    seed: int | None = None
    cfg: float | None = None
    steps: int | None = None
    loras: list[dict] | None = None
    meta: dict | None = None


def validate_batch(data: list[dict]) -> tuple[list[dict], list[str]]:
    """Validate a list of dicts against the schema. Returns (valid_items, errors)."""
    raise NotImplementedError
