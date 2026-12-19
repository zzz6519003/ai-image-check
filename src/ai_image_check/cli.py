import argparse
import json
import sys

from .detector import detect


def main():
    parser = argparse.ArgumentParser(description="Inspect image provenance evidence")
    parser.add_argument("image")
    parser.add_argument("--no-ocr", action="store_true")
    parser.add_argument("--no-c2pa", action="store_true")
    parser.add_argument("--language", default="chi_sim+eng")
    args = parser.parse_args()
    try:
        result = detect(args.image, ocr=not args.no_ocr, c2pa=not args.no_c2pa,
                        language=args.language)
    except (OSError, ValueError) as exc:
        print(f"Cannot read image: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
