"""Build a normalized incident-response timeline from local JSONL evidence."""

from __future__ import annotations

import argparse
import csv
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def normalize(event: dict, source_path: str = "") -> dict:
    if "timestamp" not in event:
        raise ValueError("event is missing timestamp")
    parsed = parse_time(str(event["timestamp"]))
    return {
        "timestamp": parsed.isoformat().replace("+00:00", "Z"),
        "source": str(event.get("source") or source_path or "unknown"),
        "event": str(event.get("event") or event.get("action") or "unknown"),
        "actor": str(event.get("actor") or event.get("username") or ""),
        "host": str(event.get("host") or event.get("device") or ""),
        "details": str(event.get("details") or event.get("message") or ""),
    }


def load_jsonl(path: Path) -> list[dict]:
    result = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            result.append(normalize(json.loads(line), path.name))
        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"{path}:{line_number}: {exc}") from exc
    return result


def build_timeline(events: Iterable[dict], after: str | None = None, before: str | None = None) -> list[dict]:
    after_time = parse_time(after) if after else None
    before_time = parse_time(before) if before else None
    selected = []
    for event in events:
        timestamp = parse_time(event["timestamp"])
        if after_time and timestamp < after_time:
            continue
        if before_time and timestamp > before_time:
            continue
        selected.append(event)
    return sorted(selected, key=lambda item: item["timestamp"])


def as_csv(events: Iterable[dict]) -> str:
    output = io.StringIO()
    fields = ["timestamp", "source", "event", "actor", "host", "details"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(events)
    return output.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--after")
    parser.add_argument("--before")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    events = build_timeline((event for path in args.paths for event in load_jsonl(path)), args.after, args.before)
    if args.csv:
        args.csv.write_text(as_csv(events), encoding="utf-8")
    print(json.dumps(events, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
