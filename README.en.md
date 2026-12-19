# ai-image-check

English | [简体中文](README.md)

A Python library for inspecting evidence of AI image provenance. It reads local metadata, optional C2PA claims, and visible text to provide explainable evidence.

## Installation

Requires Python 3.10 or newer.

```bash
python -m pip install -e '.[dev,c2pa]'
```

Visible text recognition requires Tesseract and the desired language data. The default OCR languages are Simplified Chinese and English. On macOS, install them with `brew install tesseract tesseract-lang`. Checks report their availability when optional components are missing.

## Usage

Run the GitHub Packages container with your image directory mounted.

```bash
docker run --rm -v "$PWD:/images:ro" ghcr.io/zzz6519003/ai-image-check-cli:v0.1.2 photo.png
```

```bash
ai-image-check photo.png
ai-image-check photo.jpg --no-ocr --no-c2pa
ai-image-check photo.png --locale en --format text --language eng
ai-image-check --locale en --help
```

The interface locale can be `auto` (the default), `en`, or `zh-CN`. Automatic selection uses Chinese for Chinese system locales and English otherwise. The `--language` option controls Tesseract independently. JSON is the default output and its keys and status codes are stable across locales. Use `--format text` for a localized report.

```python
from ai_image_check import detect

result = detect("photo.png")
print(result["verdict"], result["evidence"], result["checks"])
```

`ai_indicated` means AI-related evidence was found. `inconclusive` means the available evidence cannot establish provenance. Text and metadata can be forged, removed, or misread. C2PA claims should be assessed alongside signature validation and issuer trust. This version reads claims without verifying trusted identity. Visible Doubao text can be detected through OCR, depending on image clarity and installed language data. A lack of evidence does not establish that a human took the image.

## Invisible watermarks

General invisible watermark detection is not implemented. Systems such as SynthID require a corresponding detector or service. The current check reports `unsupported`.

## Development

```bash
pytest
ruff check .
python -m build
```

GitHub Actions runs tests, checks, and builds on pushes and pull requests. Dependabot checks dependencies weekly. Please submit sample descriptions and reproduction steps without private information through Issues.

## References

- [C2PA FAQ](https://c2pa.org/faqs/)
- [C2PA Python](https://github.com/contentauth/c2pa-python)
- [Google AI Trust and Transparency](https://cloud.google.com/security/compliance/ai-trust-and-transparency)

MIT licensed. See [LICENSE](LICENSE).

Pushing a `v*` tag triggers the release workflow to build distributions and create a GitHub Release. The tag version should match `pyproject.toml`.
