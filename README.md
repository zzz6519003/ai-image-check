# ai-image-check

[English](#english) | [简体中文](#简体中文)

[![CI](https://github.com/zzz6519003/ai-image-check/actions/workflows/ci.yml/badge.svg)](https://github.com/zzz6519003/ai-image-check/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 简体中文

面向 Python 的 AI 图片来源线索检测库。首版在本地读取元数据、可选的 C2PA 声明及可见文字，输出可解释的证据。

### 安装

需要 Python 3.10+。

```bash
python -m pip install -e '.[dev,c2pa]'
```

可见文字识别需要系统安装 Tesseract 及简体中文和英文语言包。macOS 可使用 `brew install tesseract tesseract-lang`。没有 OCR 或 C2PA 时，对应检查会报告不可用。

### 使用

GitHub Packages 容器镜像可通过挂载图片目录运行。

```bash
docker run --rm -v "$PWD:/images:ro" ghcr.io/zzz6519003/ai-image-check-cli:v0.1.2 photo.png
```

```bash
ai-image-check photo.png
ai-image-check photo.jpg --no-ocr --no-c2pa
ai-image-check photo.png --locale zh-CN --format text
ai-image-check photo.png --locale en --format text
```

`--locale` 控制界面语言，支持 `auto`（默认）、`en` 和 `zh-CN`。默认输出 JSON，字段和值保持稳定。`--format text` 输出本地化文本。`--language` 单独控制 Tesseract 的 OCR 语言代码，例如 `--language eng`。

```python
from ai_image_check import detect

result = detect("photo.png")
print(result["verdict"], result["evidence"], result["checks"])
```

`ai_indicated` 表示发现 AI 相关线索，`inconclusive` 表示无法判断。文字和元数据可以被伪造、删除或误识别。C2PA 声明也需要结合签名验证结果及签发方信任情况判断，本版只读取声明，不验证可信身份。豆包文字标识可通过 OCR 命中，具体效果取决于清晰度和语言包。图片不含线索时不能断言由真人拍摄。

### 不可见水印

安装可选组件后可检查 Diffusers SDXL 固定水印。

```bash
python -m pip install -e '.[watermark]'
ai-image-check photo.png --format text
ai-image-check photo.png --no-watermark
```

检测使用 48 位完全匹配，输出仅为来源线索。压缩、裁剪或不同生成配置可能导致漏检。组件缺失时返回 `watermark_sdk_unavailable`。SynthID 和其他专有水印尚未接入。参考 [Diffusers SDXL 水印实现](https://github.com/huggingface/diffusers/blob/main/src/diffusers/pipelines/stable_diffusion_xl/watermark.py)。

### 开发

```bash
pytest
ruff check .
python -m build
```

GitHub Actions 在推送和 PR 时运行测试、检查及构建。Dependabot 每周检查依赖更新。欢迎通过 Issues 提交不含隐私的样本描述和复现步骤。

### 参考

- [C2PA FAQ](https://c2pa.org/faqs/)
- [C2PA Python](https://github.com/contentauth/c2pa-python)
- [Google AI Trust and Transparency](https://cloud.google.com/security/compliance/ai-trust-and-transparency)

MIT 许可，见 LICENSE。

推送 `v*` 标签会触发 Release 工作流，构建发行包并创建 GitHub Release。标签版本应与 pyproject.toml 中的版本保持一致。

可选 SDK 集成测试可使用 `AI_IMAGE_CHECK_WATERMARK_TEST=1 pytest tests/test_watermark.py`。该组件会安装较大的 PyTorch 和 OpenCV 依赖。

---

## English

[English](#english) | [简体中文](#简体中文)

A Python library for inspecting evidence of AI image provenance. It reads local metadata, optional C2PA claims, and visible text to provide explainable evidence.

### Installation

Requires Python 3.10 or newer.

```bash
python -m pip install -e '.[dev,c2pa]'
```

Visible text recognition requires Tesseract and the desired language data. The default OCR languages are Simplified Chinese and English. On macOS, install them with `brew install tesseract tesseract-lang`. Checks report their availability when optional components are missing.

### Usage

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

### Invisible watermarks

Install the optional SDXL detector with `pip install -e '.[watermark]'`. Use `--no-watermark` to disable it. The detector requires an exact 48-bit match to the Diffusers SDXL fixed message. A match is evidence only. Compression, cropping and different generation settings can cause missed detections. Missing dependencies return `watermark_sdk_unavailable`. SynthID and other proprietary schemes are not supported. See the [Diffusers implementation](https://github.com/huggingface/diffusers/blob/main/src/diffusers/pipelines/stable_diffusion_xl/watermark.py).

### Development

```bash
pytest
ruff check .
python -m build
```

GitHub Actions runs tests, checks, and builds on pushes and pull requests. Dependabot checks dependencies weekly. Please submit sample descriptions and reproduction steps without private information through Issues.

### References

- [C2PA FAQ](https://c2pa.org/faqs/)
- [C2PA Python](https://github.com/contentauth/c2pa-python)
- [Google AI Trust and Transparency](https://cloud.google.com/security/compliance/ai-trust-and-transparency)

MIT licensed. See [LICENSE](LICENSE).

Pushing a `v*` tag triggers the release workflow to build distributions and create a GitHub Release. The tag version should match `pyproject.toml`.

Run the optional SDK integration test with `AI_IMAGE_CHECK_WATERMARK_TEST=1 pytest tests/test_watermark.py`. The optional dependency includes PyTorch and OpenCV and can be large.
