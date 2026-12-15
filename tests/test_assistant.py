import json
import io
import os
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

from assistant import SAFE_FALLBACK, answer, call_llm
from baseline import answer as baseline_answer


def fake_client(system, user):
    return {"answer": "mock answer", "input_tokens": len(system.split()), "output_tokens": 2}


class AssistantTests(unittest.TestCase):
    def test_provider_payload_uses_expected_instruction_role(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "choices": [{"message": {"content": "ok"}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1},
        }).encode()
        for base_url, expected_role in (
            ("https://api.openai.com/v1", "developer"),
            ("https://generativelanguage.googleapis.com/v1beta/openai/", "system"),
            ("https://api.groq.com/openai/v1", "system"),
        ):
            with self.subTest(base_url=base_url):
                with patch.dict(os.environ, {
                    "LLM_API_KEY": "test-key", "GROQ_API_KEY": "groq-test-key",
                    "LLM_MODEL": "test-model", "LLM_BASE_URL": base_url,
                }), patch("assistant.urllib.request.urlopen", return_value=response) as urlopen:
                    call_llm("instruction", "question")
                    request = urlopen.call_args.args[0]
                    payload = json.loads(request.data)
                    self.assertEqual(payload["messages"][0]["role"], expected_role)
                    if "api.groq.com" in base_url:
                        self.assertEqual(request.get_header("Authorization"), "Bearer groq-test-key")
                    if "generativelanguage.googleapis.com" in base_url:
                        self.assertEqual(payload["reasoning_effort"], "low")
                    else:
                        self.assertNotIn("reasoning_effort", payload)

    def test_provider_error_array_preserves_actionable_message(self):
        body = json.dumps([{"error": {
            "code": 503, "status": "UNAVAILABLE",
            "message": "This model is currently experiencing high demand.",
        }}]).encode()
        error = urllib.error.HTTPError("https://example.test", 503, "Unavailable", {}, io.BytesIO(body))
        with patch.dict(os.environ, {
            "LLM_API_KEY": "test-key", "LLM_MODEL": "test-model",
            "LLM_BASE_URL": "https://generativelanguage.googleapis.com/v1beta/openai/",
        }), patch("assistant.urllib.request.urlopen", side_effect=error):
            with self.assertRaisesRegex(RuntimeError, "UNAVAILABLE.*high demand"):
                call_llm("instruction", "question")

    def test_groq_model_setting_overrides_generic_model(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "choices": [{"message": {"content": "ok"}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1},
        }).encode()
        with patch.dict(os.environ, {
            "LLM_API_KEY": "stale-other-provider-key", "GROQ_API_KEY": "groq-test-key",
            "LLM_MODEL": "old-model", "GROQ_MODEL": "openai/gpt-oss-120b",
            "LLM_BASE_URL": "https://api.groq.com/openai/v1",
        }), patch("assistant.urllib.request.urlopen", return_value=response) as urlopen:
            call_llm("instruction", "question")
        payload = json.loads(urlopen.call_args.args[0].data)
        self.assertEqual(payload["model"], "openai/gpt-oss-120b")

    def test_groq_placeholder_key_fails_before_network_call(self):
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "your-groq-api-key", "GROQ_MODEL": "openai/gpt-oss-120b",
            "LLM_BASE_URL": "https://api.groq.com/openai/v1",
        }), patch("assistant.urllib.request.urlopen") as urlopen:
            with self.assertRaisesRegex(RuntimeError, "Set GROQ_API_KEY and GROQ_MODEL"):
                call_llm("instruction", "question")
        urlopen.assert_not_called()

    def test_retrieval_prompt_contains_only_a_few_entries(self):
        result = answer("How do I make cold brew at home?", client=fake_client)
        self.assertLessEqual(len(result["kb_ids"]), 3)
        self.assertEqual(result["answer"], "mock answer")
        self.assertTrue(result["llm_called"])

    def test_unknown_question_skips_llm_and_uses_safe_fallback(self):
        def should_not_call(*_):
            raise AssertionError("LLM should be skipped")
        result = answer("Who won the IPL last year?", client=should_not_call)
        self.assertEqual(result["answer"], SAFE_FALLBACK)
        self.assertFalse(result["llm_called"])
        self.assertEqual(result["input_tokens"], 0)

    def test_baseline_sends_full_knowledge_base(self):
        captured = {}
        def capture(system, user):
            captured["system"] = system
            return {"answer": "baseline", "input_tokens": 1000, "output_tokens": 1}
        baseline_answer("cold brew", client=capture)
        self.assertIn("kb-018", captured["system"])


if __name__ == "__main__":
    unittest.main()
