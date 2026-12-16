"""A registered OCR mode and its deployment requirements."""

from dataclasses import dataclass


@dataclass(frozen=True)
class OCRMode:
    name: str
    device: str = "cpu"
    file_types: tuple[str, ...] = ()
    installed: bool = True
