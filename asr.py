"""Local speech recognition. Run python asr.py --help for options."""
import argparse
import json
from pathlib import Path
import sys

from noesis_asr.metrics import wer
from noesis_asr.baseline.whisper import transcribe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--model", default="base")
    parser.add_argument("--language", help="Language code such as en or fr (default auto)")
    parser.add_argument("--reference", type=Path, help="UTF-8 plain text for scoring")
    parser.add_argument("--no-vad", action="store_true", help="Keep silence")
    args = parser.parse_args()
    if not args.audio.is_file():
        parser.error("Audio file not found")
    result = transcribe(args.audio, args.model, args.language, not args.no_vad)
    if args.reference:
        result["wer"] = wer(args.reference.read_text(encoding="utf-8"), result["text"])
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
