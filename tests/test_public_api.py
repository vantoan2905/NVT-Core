import json
import sys
from importlib.metadata import EntryPoint, EntryPoints
from unittest.mock import Mock, patch

import pytest

from eke_ocr_core import (
    OCRConfig,
    OCRCore,
    OCRResult,
    ProviderUnavailableError,
    TextRegion,
    UnknownProviderError,
    available_providers,
    recognize,
    result_to_dict,
)


def test_one_shot_recognition_and_transport(tmp_path):
    image = tmp_path / "sample.png"
    expected = OCRResult("tesseract", (TextRegion("Chào"),), markdown="**Chào**")
    with patch("eke_ocr_core.ocr_core.TesseractProvider") as tesseract:
        tesseract.return_value = Mock(recognize=Mock(return_value=expected))
        actual = recognize(image, language="vie")
    tesseract.assert_called_once_with(language="vie")
    tesseract.return_value.recognize.assert_called_once_with(image)
    assert actual is expected
    assert result_to_dict(actual) == actual.json
    assert actual.json["markdown"] == "**Chào**"
    payload = result_to_dict(actual, include_markdown=True)
    assert json.loads(json.dumps(payload)) == {"md": "**Chào**", "json": actual.json}


def test_installed_plugin_is_loaded_only_when_selected(tmp_path, monkeypatch):
    info = tmp_path / "fixture_ocr-1.0.dist-info"
    info.mkdir()
    (info / "entry_points.txt").write_text(
        "[eke_ocr_core.providers]\nfixture-docs = fixture_ocr:Provider\n", encoding="utf-8"
    )
    (tmp_path / "fixture_ocr.py").write_text(
        """from eke_ocr_core import OCRResult, TextRegion

class Provider:
    def __init__(self, config):
        self.language = config.language

    def recognize(self, path):
        return OCRResult("fixture-docs", (TextRegion(str(path)),), {"language": self.language})
""",
        encoding="utf-8",
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    assert {"fixture-docs", "tesseract", "paddleocr"} <= set(available_providers())
    assert "fixture_ocr" not in sys.modules
    try:
        result = recognize("example.pdf", provider="fixture-docs", language="vi")
        assert result.json["provider"] == "fixture-docs"
        assert result.json["metadata"] == {"language": "vi"}
        assert result.md == "example.pdf"
    finally:
        sys.modules.pop("fixture_ocr", None)


def test_unknown_duplicate_and_missing_plugins():
    entry = EntryPoint("custom", "missing_ocr_fixture:factory", "eke_ocr_core.providers")
    with patch("eke_ocr_core.ocr_core.entry_points") as discover:
        discover.return_value = EntryPoints([])
        with pytest.raises(UnknownProviderError):
            OCRCore(OCRConfig(provider="custom"))
        discover.return_value = EntryPoints([entry, entry])
        with pytest.raises(ProviderUnavailableError, match="Multiple"):
            OCRCore(OCRConfig(provider="custom"))
        discover.return_value = EntryPoints([entry])
        with pytest.raises(ProviderUnavailableError, match="Could not import"):
            OCRCore(OCRConfig(provider="custom"))


def test_invalid_provider_contract():
    with pytest.raises(TypeError, match="implement recognize"):
        OCRCore(provider=Mock(recognize="not callable"))
    core = OCRCore(provider=Mock(recognize=Mock(return_value="raw text")))
    with pytest.raises(TypeError, match="return OCRResult"):
        core.recognize("image.png")
