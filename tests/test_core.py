from unittest.mock import Mock, patch

import pytest

from nvt_ocr_core import OCRConfig, OCRCore, OCRResult, TextRegion
from nvt_ocr_local import OCRResult as LocalResult


def test_core_preserves_custom_result_and_uses_provider_for_every_path():
    result = LocalResult("custom", (TextRegion("Chào"),), markdown="**Chào**")
    provider = Mock(recognize=Mock(return_value=result))
    actual = OCRCore(provider=provider).recognize("invoice.pdf")
    assert actual is result
    assert actual.md == "**Chào**"
    assert actual.json["text"] == "Chào"
    provider.recognize.assert_called_once_with("invoice.pdf")


def test_pdf_uses_marker_once_and_keeps_page_and_image_data(tmp_path):
    path = tmp_path / "report.PDF"
    result = OCRResult(
        "marker",
        (TextRegion("Title", page_id=1),),
        markdown="# Title",
        images={"figure.png": object()},
    )
    with patch("nvt_ocr_core.ocr_core.PDFPasser") as pdf:
        pdf.return_value.extract_text.return_value = result
        actual = OCRCore().recognize(path)
    pdf.assert_called_once_with(path)
    pdf.return_value.extract_text.assert_called_once_with()
    assert actual is result
    assert actual.json["regions"][0]["page_id"] == 1
    assert actual.md == "# Title"
    assert actual.images is result.images


def test_configured_paddle_engine_is_reused():
    with patch("nvt_ocr_core.ocr_core.PaddleOCRProvider") as paddle:
        paddle.return_value = Mock(recognize=Mock(return_value=OCRResult("paddleocr")))
        core = OCRCore(OCRConfig(provider="paddleocr", language="vi", device="gpu:0"))
        core.recognize("one.png")
        core.recognize("two.png")
    paddle.assert_called_once_with(language="vi", device="gpu:0")
    assert paddle.return_value.recognize.call_count == 2


def test_tesseract_requires_cpu():
    with pytest.raises(ValueError, match="cpu"):
        OCRCore(OCRConfig(device="gpu:0"))


def test_manager_options_reach_image_providers():
    config = OCRConfig(provider="paddleocr", options={"enable_mkldnn": False})
    with patch("nvt_ocr_core.ocr_core.PaddleOCRProvider") as paddle:
        paddle.return_value = Mock(recognize=Mock(return_value=OCRResult("paddleocr")))
        OCRCore(config)
    paddle.assert_called_once_with(language="en", device="cpu", enable_mkldnn=False)
