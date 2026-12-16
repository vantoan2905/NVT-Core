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
from .ocr_mode import OCRMode
from .ocr_mode_catalog import OCRModeCatalog, get_ocr_modes
from .serialization import result_to_dict
from .unknown_provider_error import UnknownProviderError

__all__ = [
    "InvalidImageError",
    "OCRConfig",
    "OCRCore",
    "OCRMode",
    "OCRModeCatalog",
    "OCRError",
    "OCRProvider",
    "OCRResult",
    "ProviderUnavailableError",
    "TextRegion",
    "UnknownProviderError",
    "available_providers",
    "get_ocr_modes",
    "recognize",
    "result_to_dict",
]
