"""Command-line interface."""
import argparse
import json
from pathlib import Path
from .engine import load_jsonl, audit_events
from .report import write_json, write_html
from .benchmark import run_benchmark

def main():
    parser = argparse.ArgumentParser(prog="voiceguard", description="AI voice-agent safety audit")
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit")
    audit.add_argument("--input", required=True)
    audit.add_argument("--json-out", default="reports/audit.json")
    audit.add_argument("--html-out", default="reports/audit.html")
    audit.add_argument("--workers", type=int, default=4)
    bench = sub.add_parser("benchmark")
    bench.add_argument("--sessions", type=int, default=10000)
    bench.add_argument("--events-per-session", type=int, default=8)
    bench.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    if args.command == "audit":
        events, errors = load_jsonl(args.input)
        result = audit_events(events, workers=args.workers)
        result.input_errors = errors
        write_json(result, args.json_out, errors)
        write_html(result, args.html_out, errors)
        print(json.dumps(result.summary(), indent=2))
        print(f"JSON report: {args.json_out}\nHTML report: {args.html_out}")
        return 2 if errors else 0

    result = run_benchmark(args.sessions, args.events_per_session, args.workers)
    Path("reports").mkdir(exist_ok=True)
    Path("reports/benchmark.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
