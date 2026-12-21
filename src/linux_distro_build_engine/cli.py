"""Command-line interface for offline planning."""

from __future__ import annotations

import argparse
import json
import sys

from .planner import PlanError, load_lock, make_plan


def main() -> int:
    parser = argparse.ArgumentParser(prog="linux-distro-build-engine")
    sub = parser.add_subparsers(dest="command", required=True)
    plan_parser = sub.add_parser("plan", help="validate a request and emit an offline build plan")
    plan_parser.add_argument("--request", default="-", help="JSON request file; '-' reads stdin")
    plan_parser.add_argument("--source-lock", default="source-lock.json")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read() if args.request == "-" else open(args.request, encoding="utf-8").read()
        request = json.loads(raw)
        lock = load_lock(args.source_lock)
        result = make_plan(request, lock)
    except (OSError, json.JSONDecodeError, PlanError) as exc:
        print(json.dumps({"status": "blocked", "error": str(exc)}), file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
