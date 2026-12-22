import json
import tempfile
import unittest
from pathlib import Path

from utils import process_and_append_tweets


class CleaningTests(unittest.TestCase):
    def test_overlapping_batches(self):
        def entry(key):
            result = {
                "rest_id": key,
                "core": {"user_results": {"result": {"core": {"name": "Ada"}}}},
                "legacy": {"full_text": "Hello", "extended_entities": {"media": []}},
            }
            return {"entryId": "tweet-" + key, "content": {
                "itemContent": {"tweet_results": {"result": result}}}}

        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "input.json"
            output = Path(tmp) / "output.json"
            output.write_text('[{"serial_no": 1, "content": "legacy"}]')
            for ids, count in [(["1", "1"], 1), (["1", "2"], 1), (["2"], 0)]:
                batch = {"type": "TimelineAddEntries", "entries": [entry(i) for i in ids]}
                timeline = {"instructions": [batch]}
                raw.write_text(json.dumps({"data": {"search_by_raw_query": {
                    "search_timeline": {"timeline": timeline}}}}))
                self.assertEqual(process_and_append_tweets(raw, output), count)
            rows = json.loads(output.read_text())
            self.assertEqual([r["serial_no"] for r in rows], [1, 2, 3])
            self.assertEqual([r.get("tweet_id") for r in rows], [None, "1", "2"])
