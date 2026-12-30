"""Recognize files with bundled providers or installed Python plugins."""
import asyncio
from importlib.metadata import entry_points
from pathlib import Path
from threading import Lock

from nvt_ocr_local import OCRProvider, OCRResult, ProviderUnavailableError
from nvt_ocr_local.marker import MarkerPDFProvider
from nvt_ocr_local.paddle import PaddleOCRProvider
from nvt_ocr_local.pdf_passer import PDFPasser
from nvt_ocr_local.tesseract import TesseractProvider

from .ocr_config import OCRConfig
from .unknown_provider_error import UnknownProviderError

_PLUGIN_GROUP = "nvt_ocr_core.providers"


def _tesseract(config: OCRConfig) -> OCRProvider:
    if config.device != "cpu":
        raise ValueError("Tesseract supports only the cpu device")
    return TesseractProvider(language=config.language or "eng", **config.options)


def _paddle(config: OCRConfig) -> OCRProvider:
    return PaddleOCRProvider(language=config.language or "en", device=config.device, **config.options)


_IMAGE_PROVIDERS = {"tesseract": _tesseract, "paddleocr": _paddle}


def _marker(_config: OCRConfig) -> OCRProvider:
    return MarkerPDFProvider()


_BUILTIN_PROVIDERS = {**_IMAGE_PROVIDERS, "marker": _marker}


def available_providers() -> tuple[str, ...]:
    """List selectable names without importing plugins or loading OCR models."""
    names = {entry.name for entry in entry_points(group=_PLUGIN_GROUP)}
    return tuple(sorted(names.union(_BUILTIN_PROVIDERS)))


def _load_plugin(config: OCRConfig) -> OCRProvider:
    matches = entry_points(group=_PLUGIN_GROUP, name=config.provider)
    if not matches:
        raise UnknownProviderError(f"Unknown OCR provider: {config.provider}")
    if len(matches) > 1:
        raise ProviderUnavailableError(f"Multiple OCR plugins named {config.provider!r}")
    try:
        (entry,) = matches
        factory = entry.load()
        return factory(config)
    except ImportError as exc:
        raise ProviderUnavailableError(f"Could not import OCR provider {config.provider!r}") from exc


class OCRCore:
    """Reuse a provider and serialize calls on this instance."""

    def __init__(self, config: OCRConfig | None = None, *, provider: OCRProvider | None = None):
        if config is not None and provider is not None:
            raise ValueError("Pass either config or provider, not both")
        self._route_pdfs = False
        if provider is None:
            config = config or OCRConfig()
            factory = _BUILTIN_PROVIDERS.get(config.provider)
            self._route_pdfs = config.provider in _IMAGE_PROVIDERS
            provider = factory(config) if factory is not None else _load_plugin(config)
        if not isinstance(provider, OCRProvider) or not callable(provider.recognize):
            raise TypeError("provider must implement recognize(image)")
        self._provider = provider
        self._lock = Lock()

    def recognize(self, image: str | Path) -> OCRResult:
        """Run one extraction and return both views on the original result."""
        with self._lock:
            if self._route_pdfs and Path(image).suffix.lower() == ".pdf":
                return PDFPasser(image).extract_text()
            result = self._provider.recognize(image)
            if not isinstance(result, OCRResult):
                raise TypeError("provider.recognize() must return OCRResult")
            return result

    def close(self) -> None:
        """Release provider resources when the provider supports cleanup."""
        with self._lock:
            close = getattr(self._provider, "close", None)
            if callable(close):
                close()

    async def recognize_async(self, image: str | Path) -> OCRResult:
        """Run recognition in a worker thread without blocking the event loop."""
        return await asyncio.to_thread(self.recognize, image)


def recognize(
    image: str | Path, *, provider: str = "tesseract", language: str | None = None, device: str = "cpu"
) -> OCRResult:
    """Recognize one file. Reuse an OCRCore instance for repeated calls."""
    config = OCRConfig(provider=provider, language=language, device=device)
    return OCRCore(config).recognize(image)
