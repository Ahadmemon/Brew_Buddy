import unittest

from retrieval import load_kb, retrieve


class RetrievalTests(unittest.TestCase):
    def test_kb_has_unique_ids_and_at_least_fifteen_entries(self):
        entries = load_kb()
        self.assertGreaterEqual(len(entries), 15)
        self.assertEqual(len({entry["id"] for entry in entries}), len(entries))

    def test_cold_brew_question_returns_brewing_fact(self):
        results = retrieve("How do I make cold brew at home?")
        self.assertTrue(results)
        self.assertEqual(results[0]["id"], "kb-002")

    def test_steeped_duration_question_finds_steeping_instructions(self):
        results = retrieve("How long is Daily Brew steeped?")
        self.assertIn("kb-002", [entry["id"] for entry in results])

    def test_caffeine_question_returns_caffeine_fact(self):
        results = retrieve("How much caffeine is in one cold brew bottle?")
        self.assertTrue(any(entry["id"] == "kb-006" for entry in results))

    def test_hinglish_question_finds_brewing_fact(self):
        results = retrieve("Mujhe ghar par cold brew kaise banana chahiye?")
        self.assertTrue(results)
        self.assertEqual(results[0]["id"], "kb-002")

    def test_unknown_question_returns_no_unrelated_context(self):
        self.assertEqual(retrieve("Who won the IPL last year?"), [])

    def test_result_count_is_bounded(self):
        self.assertLessEqual(len(retrieve("coffee cold brew", limit=2)), 2)

    def test_nonpositive_limit_returns_empty(self):
        self.assertEqual(retrieve("cold brew", limit=0), [])


if __name__ == "__main__":
    unittest.main()
