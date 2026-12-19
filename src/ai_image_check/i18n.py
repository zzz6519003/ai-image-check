"""Translations for user-facing messages. Result codes remain language independent."""

import locale

MESSAGES = {
    "en": {
        "description": "Inspect image provenance evidence",
        "arguments": "Arguments",
        "options": "Options",
        "help": "Show this help message and exit",
        "image": "Path to the image",
        "no_watermark": "Disable SDXL watermark detection",
        "watermark_sdk_unavailable": "Watermark SDK unavailable",
        "watermark_failed": "Watermark detection failed",
        "image_too_small": "Image too small",
        "sdxl_watermark_hint": "SDXL watermark hint",
        "no_ocr": "Disable visible text recognition",
        "no_c2pa": "Disable C2PA manifest inspection",
        "ocr_language": "Tesseract language codes (default: chi_sim+eng)",
        "locale": "Interface language (default: auto)",
        "format": "Output format (default: json)",
        "cannot_read": "Cannot read image",
        "error": "error",
        "usage": "usage",
        "verdict": "Verdict",
        "evidence": "Evidence",
        "checks": "Checks",
        "none": "None",
        "ai_indicated": "AI-related evidence found",
        "inconclusive": "Inconclusive",
        "metadata": "Metadata",
        "c2pa": "C2PA",
        "ocr": "Visible text recognition",
        "invisible_watermark": "Invisible watermark",
        "metadata_hint": "Metadata hint",
        "c2pa_ai_claim": "C2PA AI claim",
        "visible_text_hint": "Visible text hint",
        "checked": "Checked",
        "disabled": "Disabled",
        "unsupported": "Unsupported",
        "tesseract_unavailable": "Tesseract unavailable",
        "ocr_failed": "Text recognition failed",
        "c2pa_sdk_unavailable": "C2PA SDK unavailable",
        "c2pa_unavailable_or_unreadable": "C2PA manifest unavailable or unreadable",
        "active manifest claim": "Active manifest claim",
    },
    "zh-CN": {
        "description": "检查图片来源证据",
        "arguments": "位置参数",
        "options": "选项",
        "help": "显示帮助并退出",
        "image": "图片路径",
        "no_watermark": "禁用 SDXL 水印检测",
        "watermark_sdk_unavailable": "水印组件不可用",
        "watermark_failed": "水印检测失败",
        "image_too_small": "图片尺寸过小",
        "sdxl_watermark_hint": "SDXL 水印线索",
        "no_ocr": "禁用可见文字识别",
        "no_c2pa": "禁用 C2PA 声明检查",
        "ocr_language": "Tesseract 语言代码（默认 chi_sim+eng）",
        "locale": "界面语言（默认 auto）",
        "format": "输出格式（默认 json）",
        "cannot_read": "无法读取图片",
        "error": "错误",
        "usage": "用法",
        "verdict": "结论",
        "evidence": "证据",
        "checks": "检查项",
        "none": "无",
        "ai_indicated": "发现 AI 相关线索",
        "inconclusive": "无法判断",
        "metadata": "元数据",
        "c2pa": "C2PA",
        "ocr": "可见文字识别",
        "invisible_watermark": "不可见水印",
        "metadata_hint": "元数据线索",
        "c2pa_ai_claim": "C2PA AI 声明",
        "visible_text_hint": "可见文字线索",
        "checked": "已检查",
        "disabled": "已禁用",
        "unsupported": "暂不支持",
        "tesseract_unavailable": "Tesseract 不可用",
        "ocr_failed": "文字识别失败",
        "c2pa_sdk_unavailable": "C2PA SDK 不可用",
        "c2pa_unavailable_or_unreadable": "C2PA 声明不可用或无法读取",
        "active manifest claim": "活动声明中的线索",
    },
}


def resolve_locale(requested="auto"):
    """Resolve the interface locale, falling back to English for other locales."""
    if requested in MESSAGES:
        return requested
    if requested != "auto":
        raise ValueError(f"Unsupported locale: {requested}")
    try:
        system_locale = locale.getlocale()[0] or ""
    except (ValueError, TypeError):
        system_locale = ""
    return "zh-CN" if system_locale.lower().startswith("zh") else "en"


def translator(language):
    messages = MESSAGES[resolve_locale(language)]
    return lambda key: messages.get(key, key)


def format_text(result, language="auto"):
    """Render a human-readable view without changing the machine-readable result."""
    translate = translator(language)
    lines = [f"{translate('verdict')}: {translate(result['verdict'])}", translate("evidence")]
    for item in result["evidence"]:
        lines.append(f"  - {translate(item['type'])} — {translate(item['detail'])}")
    if not result["evidence"]:
        lines.append(f"  {translate('none')}")
    lines.append(translate("checks"))
    for check, status in result["checks"].items():
        lines.append(f"  - {translate(check)}: {translate(status)}")
    return "\n".join(lines)
