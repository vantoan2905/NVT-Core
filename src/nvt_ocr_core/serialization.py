"""JSON transport helpers for applications using Core directly or via the SDK."""
import json
from typing import Any

from nvt_ocr_local import OCRResult


def result_to_dict(result: OCRResult, *, include_markdown: bool = False) -> dict[str, Any]:
    """Serialize both views on request, keeping the existing flat JSON default."""
    payload = {"json": result.json, "md": result.md} if include_markdown else result.json
    json.dumps(payload, allow_nan=False)
    return payload
