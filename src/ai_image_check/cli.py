import argparse
import json
import sys

from .detector import detect
from .i18n import format_text, resolve_locale, translator


class LocalizedParser(argparse.ArgumentParser):
    def __init__(self, *args, language="en", **kwargs):
        self.translate = translator(language)
        super().__init__(*args, **kwargs)
        self._positionals.title = self.translate("arguments")
        self._optionals.title = self.translate("options")

    def format_usage(self):
        return super().format_usage().replace("usage:", self.translate("usage") + ":", 1)

    def format_help(self):
        return super().format_help().replace("usage:", self.translate("usage") + ":", 1)

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: {self.translate('error')}: {message}\n")


def build_parser(language):
    translate = translator(language)
    parser = LocalizedParser(
        language=language, description=translate("description"), add_help=False
    )
    parser.add_argument("-h", "--help", action="help", help=translate("help"))
    parser.add_argument("image", help=translate("image"))
    parser.add_argument("--no-ocr", action="store_true", help=translate("no_ocr"))
    parser.add_argument("--no-watermark", action="store_true", help=translate("no_watermark"))
    parser.add_argument("--no-c2pa", action="store_true", help=translate("no_c2pa"))
    parser.add_argument("--language", default="chi_sim+eng", help=translate("ocr_language"))
    parser.add_argument("--locale", choices=("auto", "en", "zh-CN"), default="auto",
                        help=translate("locale"))
    parser.add_argument("--format", choices=("json", "text"), default="json",
                        help=translate("format"))
    return parser


def main(argv=None):
    # Read the interface locale first so that --help is localized in any position.
    preliminary = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    preliminary.add_argument("--locale", choices=("auto", "en", "zh-CN"), default="auto")
    selected, _ = preliminary.parse_known_args(argv)
    language = resolve_locale(selected.locale)
    translate = translator(language)
    args = build_parser(language).parse_args(argv)
    try:
        result = detect(args.image, ocr=not args.no_ocr, c2pa=not args.no_c2pa,
                        language=args.language, watermark=not args.no_watermark)
    except (OSError, ValueError) as exc:
        print(f"{translate('cannot_read')}: {exc}", file=sys.stderr)
        return 2
    if args.format == "text":
        print(format_text(result, language))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
