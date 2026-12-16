from dataclasses import dataclass


@dataclass(frozen=True)
class OCRConfig:
    """Settings passed to a built-in provider or installed provider factory."""

    provider: str = "tesseract"
    language: str | None = None
    device: str = "cpu"
