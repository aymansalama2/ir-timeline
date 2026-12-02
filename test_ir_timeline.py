import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from ir_timeline import as_csv, build_timeline, load_jsonl


class TimelineTests(unittest.TestCase):
    def test_fixture_is_sorted_and_normalized(self):
        events = load_jsonl(Path(__file__).parent / "events.jsonl")
        result = build_timeline(reversed(events))
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["timestamp"], "2026-12-02T09:00:00Z")
        self.assertIn("timestamp,source", as_csv(result))

    def test_filters_by_time(self):
        events = load_jsonl(Path(__file__).parent / "events.jsonl")
        result = build_timeline(events, after="2026-12-02T09:04:00Z")
        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()
