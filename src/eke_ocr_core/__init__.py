"""Public OCR routing API and the shared local result contract."""
from eke_ocr_local import (
    InvalidImageError,
    OCRError,
    OCRProvider,
    OCRResult,
    ProviderUnavailableError,
    TextRegion,
)

from .ocr_config import OCRConfig
from .ocr_core import OCRCore, available_providers, recognize
from .serialization import result_to_dict
from .unknown_provider_error import UnknownProviderError

__all__ = [
    "InvalidImageError",
    "OCRConfig",
    "OCRCore",
    "OCRError",
    "OCRProvider",
    "OCRResult",
    "ProviderUnavailableError",
    "TextRegion",
    "UnknownProviderError",
    "available_providers",
    "recognize",
    "result_to_dict",
]
