# EKE OCR Core

Use `eke_ocr_core` directly in any Python 3.12+ application. The only EKE
dependency is `eke-ocr-local`. The SDK, HTTP server and database are optional
application components.

## Install

From the EKE-Ops workspace root, install the two local packages together.

```bash
python -m pip install ./EKE-Lib-local ./EKE-Core
```

For an application outside the workspace, copy the Core and local library
wheels into a directory named `wheels` and install both in the same environment.

```bash
python -m pip install ./wheels/eke_ocr_local-*.whl ./wheels/eke_ocr_core-*.whl
```

Pip resolves the remaining dependencies from your configured package index.
Install the Tesseract executable and required language data separately. For
PaddleOCR, install the local library with its `paddle` extra. Marker and
PaddleOCR may download models on first use.

## Recognize one document

```python
from eke_ocr_core import recognize, result_to_dict

result = recognize("invoice.png", language="vie+eng")
print(result.md)
print(result.json["regions"])
payload = result_to_dict(result, include_markdown=True)
```

The payload has two keys, `md` for Markdown and `json` for a dictionary with
`provider`, `text`, `regions` and `metadata`. Both come from one recognition
run. The default `result_to_dict(result)` returns just the structured dictionary.

The built-in image providers are `tesseract` (default) and `paddleocr`.
With either selection, Core routes files ending in `.pdf` to Marker. PDF
regions include a zero-based `page_id`. Binary images stay in `result.images`
outside the JSON payload.

## Reuse a provider

```python
from eke_ocr_core import OCRConfig, OCRCore

core = OCRCore(OCRConfig(provider="paddleocr", language="en", device="cpu", options={"enable_mkldnn": False}))
result = core.recognize("page.png")

async def read_document(path):
    return await core.recognize_async(path)
```

Calls on one instance are serialized. Exceptions propagate to the caller.
Cancelling an async wait does not interrupt recognition already running in a thread.

## Supply a provider

Pass a provider object directly for an application-specific integration.
Its `recognize(path)` method must return an `OCRResult`. This example delegates
to an existing text extractor.

```python
from eke_ocr_core import OCRCore, OCRResult, TextRegion

class TextAdapter:
    def __init__(self, extract):
        self.extract = extract

    def recognize(self, path):
        text = self.extract(path)
        return OCRResult("custom", (TextRegion(text),))

def make_core(extract):
    return OCRCore(provider=TextAdapter(extract))
```

To distribute a named provider, register a factory in the provider package's
`pyproject.toml`. The factory receives one `OCRConfig` and returns a provider.

```toml
[project.entry-points."eke_ocr_core.providers"]
acme = "acme_ocr:create_provider"
```

After installing that package alongside Core, select the provider by name.

```python
from eke_ocr_core import available_providers, recognize

print(available_providers())
result = recognize("invoice.pdf", provider="acme", language="vi")
```

Listing names reads package metadata without importing plugins or checking
runtime availability. Core loads only the selected plugin. Install trusted
plugins and select them through application configuration. Built-in names
are reserved. Duplicate plugin names raise `ProviderUnavailableError` on
selection. Injected and named third-party providers handle every path,
including PDFs.

## Development and packaging

From the workspace root, run the tests and build the two distributable wheels.

```bash
uv sync --project EKE-Core --locked --python 3.12
uv run --project EKE-Core python -m pytest EKE-Core/tests
uv build --wheel --out-dir EKE-Core/dist ./EKE-Lib-local
uv build --wheel --out-dir EKE-Core/dist ./EKE-Core
```

## OCR modes

`get_ocr_modes()` reports registered Core providers without loading models.
Use `catalog.count` for the number of modes and `catalog.modes` for their names,
device, file types, and installation status.

```python
from eke_ocr_core import get_ocr_modes

catalog = get_ocr_modes()
print(catalog.count)
for mode in catalog.modes:
    print(mode.name, mode.file_types, mode.installed)
```

All recognition results have a Markdown view at `result.md` and
`result.json["markdown"]`.
