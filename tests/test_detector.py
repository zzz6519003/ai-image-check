from PIL import Image, PngImagePlugin

from ai_image_check import detect, detector


def test_no_evidence_is_inconclusive(tmp_path):
    path = tmp_path / "plain.png"
    Image.new("RGB", (40, 40)).save(path)
    result = detect(path, ocr=False, c2pa=False, watermark=False)
    assert result["verdict"] == "inconclusive"
    assert result["checks"]["invisible_watermark"] == "disabled"


def test_metadata_hint(tmp_path):
    path = tmp_path / "generated.png"
    info = PngImagePlugin.PngInfo()
    info.add_text("parameters", "Stable Diffusion negative prompt: blur")
    Image.new("RGB", (40, 40)).save(path, pnginfo=info)
    assert detect(path, ocr=False, c2pa=False, watermark=False)["verdict"] == "ai_indicated"


def test_visible_text(monkeypatch, tmp_path):
    path = tmp_path / "text.png"
    Image.new("RGB", (40, 40)).save(path)
    monkeypatch.setattr(detector, "_ocr", lambda image, language: ("豆包AI生成", None))
    result = detect(path, c2pa=False)
    assert result["evidence"][0]["type"] == "visible_text_hint"


def test_missing_ocr_is_inconclusive(monkeypatch, tmp_path):
    path = tmp_path / "plain.png"
    Image.new("RGB", (40, 40)).save(path)
    monkeypatch.setattr(detector, "_ocr", lambda image, language: (None, "tesseract_unavailable"))
    result = detect(path, c2pa=False)
    assert result["verdict"] == "inconclusive"
    assert result["checks"]["ocr"] == "tesseract_unavailable"
