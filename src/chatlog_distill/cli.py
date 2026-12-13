import argparse
import json
import sys
from .core import distill, iter_transcripts, load_transcript


def main(argv=None):
    parser = argparse.ArgumentParser(prog="chatlog-distill")
    sub = parser.add_subparsers(dest="command", required=True)
    convert = sub.add_parser("convert")
    convert.add_argument("root")
    convert.add_argument("--output", required=True)
    convert.add_argument("--report")
    convert.add_argument("--min-chars", type=int, default=20)
    args = parser.parse_args(argv)
    transcripts = {path: load_transcript(path) for path in iter_transcripts(args.root)}
    result = distill(transcripts, args.min_chars)
    with open(args.output, "w", encoding="utf-8") as handle:
        for example in result["examples"]:
            handle.write(json.dumps(example, ensure_ascii=False) + "\n")
    report = {k: v for k, v in result.items() if k != "examples"}
    report["example_count"] = len(result["examples"])
    if args.report:
        open(args.report, "w", encoding="utf-8").write(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
