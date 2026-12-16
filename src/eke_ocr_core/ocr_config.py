from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class OCRConfig:
    """Settings passed to a built-in provider or installed provider factory."""

    provider: str = "tesseract"
    language: str | None = None
    device: str = "cpu"
    options: dict[str, Any] = field(default_factory=dict, kw_only=True)
