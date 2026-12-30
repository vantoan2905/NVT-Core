"""Describe the OCR modes registered in Core without loading OCR models."""

from dataclasses import dataclass
from importlib.util import find_spec
from shutil import which

from .ocr_core import available_providers
from .ocr_mode import OCRMode


@dataclass(frozen=True)
class OCRModeCatalog:
    modes: tuple[OCRMode, ...]

    @property
    def count(self) -> int:
        return len(self.modes)


def get_ocr_modes() -> OCRModeCatalog:
    """Count registered providers and report whether their runtime is installed."""
    known = {
        "marker": OCRMode(
            "marker", file_types=("pdf",), installed=find_spec("marker") is not None
        ),
        "mineru": OCRMode(
            "mineru",
            "cuda",
            ("pdf", "image"),
            installed=find_spec("mineru") is not None
            and find_spec("torch") is not None,
        ),
        "paddleocr": OCRMode(
            "paddleocr",
            file_types=("image",),
            installed=find_spec("paddleocr") is not None
            and find_spec("paddle") is not None,
        ),
        "tesseract": OCRMode(
            "tesseract", file_types=("image",), installed=which("tesseract") is not None
        ),
    }
    return OCRModeCatalog(
        tuple(known.get(name, OCRMode(name)) for name in available_providers())
    )
