"""Optional detector for the fixed watermark used by Diffusers SDXL."""

# Reference: Hugging Face Diffusers stable_diffusion_xl/watermark.py
SDXL_MESSAGE = 0b101100111110110010010000011110111011000110011110
SDXL_BITS = tuple(int(bit) for bit in bin(SDXL_MESSAGE)[2:])


def matches_sdxl(bits):
    """Require all 48 bits to match the published SDXL message."""
    return len(bits) == len(SDXL_BITS) and all(
        int(actual) == expected for actual, expected in zip(bits, SDXL_BITS)
    )


def check_sdxl(image):
    """Return evidence and status. A decoded match is a hint, not proof."""
    if min(image.size) < 256:
        return None, "image_too_small"
    try:
        import numpy as np
        from imwatermark import WatermarkDecoder
    except ImportError:
        return None, "watermark_sdk_unavailable"
    try:
        bgr = np.asarray(image.convert("RGB"))[:, :, ::-1].copy()
        bits = WatermarkDecoder("bits", len(SDXL_BITS)).decode(bgr, "dwtDct")
        return ("SDXL fixed watermark" if matches_sdxl(bits) else None), "checked"
    except (ValueError, RuntimeError, IndexError):
        return None, "watermark_failed"
