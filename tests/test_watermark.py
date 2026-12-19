from PIL import Image

from ai_image_check import detector
from ai_image_check.watermark import SDXL_BITS, matches_sdxl


def test_exact_message_only():
    assert len(SDXL_BITS) == 48
    assert matches_sdxl(SDXL_BITS)
    assert not matches_sdxl(SDXL_BITS[:-1])
    assert not matches_sdxl((1 - SDXL_BITS[0], *SDXL_BITS[1:]))


def test_watermark_evidence(monkeypatch, tmp_path):
    path = tmp_path / "image.png"
    Image.new("RGB", (300, 300)).save(path)
    monkeypatch.setattr(detector, "check_sdxl", lambda image: ("SDXL fixed watermark", "checked"))
    result = detector.detect(path, ocr=False, c2pa=False)
    assert result["verdict"] == "ai_indicated"
    assert result["evidence"][0]["type"] == "sdxl_watermark_hint"


def test_unavailable_detector(monkeypatch, tmp_path):
    path = tmp_path / "image.png"
    Image.new("RGB", (300, 300)).save(path)
    monkeypatch.setattr(detector, "check_sdxl", lambda image: (None, "watermark_sdk_unavailable"))
    result = detector.detect(path, ocr=False, c2pa=False)
    assert result["verdict"] == "inconclusive"
    assert result["checks"]["invisible_watermark"] == "watermark_sdk_unavailable"


def test_small_image():
    from ai_image_check.watermark import check_sdxl

    assert check_sdxl(Image.new("RGB", (128, 512))) == (None, "image_too_small")


def test_sdxl_round_trip():
    import os

    import pytest

    if os.environ.get("AI_IMAGE_CHECK_WATERMARK_TEST") != "1":
        pytest.skip("Set AI_IMAGE_CHECK_WATERMARK_TEST=1 to run the optional SDK test")
    import numpy as np
    from imwatermark import WatermarkEncoder

    from ai_image_check.watermark import check_sdxl

    pixels = np.random.default_rng(42).integers(0, 256, (512, 512, 3), dtype=np.uint8)
    encoder = WatermarkEncoder()
    encoder.set_watermark("bits", list(SDXL_BITS))
    marked = encoder.encode(pixels, "dwtDct")
    image = Image.fromarray(marked[:, :, ::-1])
    assert check_sdxl(image) == ("SDXL fixed watermark", "checked")
