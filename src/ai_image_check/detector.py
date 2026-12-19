"""Local evidence collection. Absence of evidence is inconclusive."""
import json
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageOps

AI_TEXT = re.compile(
    r"豆包\s*(?:AI\s*)?生成|AI\s*生成|人工智能生成|"
    r"\bAI[- ]generated\b|\bgenerated\s+by\s+(?:an?\s+)?AI\b",
    re.IGNORECASE,
)
AI_METADATA = re.compile(
    r"trainedAlgorithmicMedia|comfyui|stable diffusion|midjourney|dall[· -]?e|"
    r"parameters\s*[:=]|negative prompt\s*:", re.IGNORECASE
)


def _ocr(image, language):
    executable = shutil.which("tesseract")
    if not executable:
        return None, "tesseract_unavailable"
    import io
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    try:
        result = subprocess.run(
            [executable, "stdin", "stdout", "-l", language],
            input=buffer.getvalue(), capture_output=True, timeout=45, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None, "ocr_failed"
    if result.returncode:
        return None, "ocr_failed"
    return result.stdout.decode("utf-8", errors="replace"), None


def _c2pa(path):
    try:
        import c2pa
    except ImportError:
        return None, "c2pa_sdk_unavailable"
    try:
        with c2pa.Reader(str(path)) as reader:
            return json.loads(reader.json()), None
    except Exception:  # noqa: BLE001 - SDK errors vary by version
        return None, "c2pa_unavailable_or_unreadable"


def detect(path, *, ocr=True, language="chi_sim+eng", c2pa=True):
    """Return evidence and coverage for an image path. No probability is inferred."""
    path = Path(path)
    evidence, checks = [], {}
    with Image.open(path) as source:
        metadata = dict(source.info)
        image = ImageOps.exif_transpose(source).convert("RGB")
        # Restrict OCR dimensions to keep resource use reasonable.
        image.thumbnail((2400, 2400))
    for key, value in metadata.items():
        if isinstance(value, str) and AI_METADATA.search(value):
            evidence.append({"type": "metadata_hint", "detail": str(key)[:100]})
    checks["metadata"] = "checked"
    if c2pa:
        manifest, error = _c2pa(path)
        checks["c2pa"] = error or "checked"
        if manifest:
            active = manifest.get("active_manifest")
            record = manifest.get("manifests", {}).get(active, {})
            if "trainedAlgorithmicMedia" in json.dumps(record, ensure_ascii=False):
                evidence.append({"type": "c2pa_ai_claim", "detail": "active manifest claim"})
    else:
        checks["c2pa"] = "disabled"
    if ocr:
        text, error = _ocr(image, language)
        checks["ocr"] = error or "checked"
        if text:
            for match in AI_TEXT.finditer(text):
                evidence.append({"type": "visible_text_hint", "detail": match.group()})
    else:
        checks["ocr"] = "disabled"
    checks["invisible_watermark"] = "unsupported"
    return {
        "verdict": "ai_indicated" if evidence else "inconclusive",
        "evidence": evidence,
        "checks": checks,
    }
