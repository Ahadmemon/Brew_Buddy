import json
import tempfile
import unittest
from pathlib import Path

from chat_log import append_chat_record


class ChatLogTests(unittest.TestCase):
    def test_appends_jsonl_and_filters_credential_fields(self):
        with tempfile.TemporaryDirectory() as tempdir:
            path = Path(tempdir) / "chat.jsonl"
            append_chat_record({
                "question": "coffee?", "answer": "Yes.",
                "api_key": "never-save-this", "authorization": "secret",
            }, path)
            record = json.loads(path.read_text(encoding="utf-8").strip())
        self.assertEqual(record["question"], "coffee?")
        self.assertNotIn("api_key", record)
        self.assertNotIn("authorization", record)
        self.assertIn("recorded_at", record)


if __name__ == "__main__":
    unittest.main()
