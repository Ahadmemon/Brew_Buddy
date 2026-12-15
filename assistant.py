"""Retrieval-augmented Brew Buddy with an optional OpenAI-compatible API."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

from retrieval import retrieve

SYSTEM_RULES = (
    "You are Brew Buddy, the friendly assistant for Daily Brew coffee. "
    "Answer only from the supplied knowledge. If it is insufficient, say you "
    "are not sure and offer to connect the customer to support. Never provide "
    "medical advice. For pregnancy, heart conditions, or medication questions, "
    "tell the customer to consult their doctor. Do not invent order status. "
    "For simple questions, answer directly in one or two short sentences. "
    "Do not claim a support ticket was created unless the app confirms it."
)
SAFE_FALLBACK = "I’m not sure based on the information I have. I can connect you to our support team."


def format_context(entries: list[dict]) -> str:
    return "\n".join(f"[{entry['id']} | {entry['topic']}] {entry['text']}" for entry in entries)


def call_llm(system: str, user: str) -> dict:
    """Call an OpenAI-compatible chat completions endpoint using stdlib HTTP."""
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    is_groq = "api.groq.com" in base_url
    api_key = os.getenv("GROQ_API_KEY") if is_groq else os.getenv("LLM_API_KEY")
    model = (os.getenv("GROQ_MODEL") or os.getenv("LLM_MODEL")) if is_groq else os.getenv("LLM_MODEL")
    if not api_key or api_key.lower().startswith("your-") or not model:
        key_name = "GROQ_API_KEY" if is_groq else "LLM_API_KEY"
        model_name = "GROQ_MODEL" if is_groq else "LLM_MODEL"
        raise RuntimeError(f"Set {key_name} and {model_name} (see .env.example)")
    # Gemini and Groq's OpenAI-compatible APIs accept system instructions;
    # OpenAI's newer reasoning models use the developer role.
    instruction_role = "system" if (is_groq or "generativelanguage.googleapis.com" in base_url) else "developer"
    payload = json.dumps({
        "model": model,
        "messages": [{"role": instruction_role, "content": system}, {"role": "user", "content": user}],
        **({"reasoning_effort": "low"} if "generativelanguage.googleapis.com" in base_url else {}),
    }).encode()
    request = urllib.request.Request(
        f"{base_url}/chat/completions", data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        # Preserve the provider's actionable error code/message, never request headers.
        raw_body = exc.read().decode("utf-8", errors="replace").strip()
        try:
            error_data = json.loads(raw_body)
            if isinstance(error_data, list) and error_data:
                error_data = error_data[0]
            provider_error = error_data.get("error", error_data) if isinstance(error_data, dict) else {}
            if isinstance(provider_error, dict):
                code = provider_error.get("status") or provider_error.get("code") or provider_error.get("type")
                message = provider_error.get("message") or provider_error.get("detail") or provider_error.get("description")
            elif isinstance(provider_error, str):
                code, message = None, provider_error
            else:
                code, message = None, None
            message = message or raw_body or getattr(exc, "reason", "Request rejected")
            message = " ".join(str(message).split())[:600]
            detail = f" [{code}]" if code else ""
        except (json.JSONDecodeError, AttributeError):
            message, detail = (raw_body or str(getattr(exc, "reason", "Request rejected"))), ""
            message = " ".join(message.split())[:600]
        raise RuntimeError(f"LLM provider returned HTTP {exc.code}{detail}: {message}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"LLM request failed: {exc}") from exc
    usage = data.get("usage", {})
    return {
        "answer": data["choices"][0]["message"]["content"].strip(),
        "input_tokens": usage.get("prompt_tokens", 0),
        "output_tokens": usage.get("completion_tokens", 0),
    }


def answer(question: str, *, client=call_llm) -> dict:
    """Answer using only the top three retrieved entries; skip calls if none match."""
    started = time.perf_counter()
    entries = retrieve(question, limit=3)
    if not entries:
        return {
            "question": question, "answer": SAFE_FALLBACK,
            "input_tokens": 0, "output_tokens": 0, "latency_s": round(time.perf_counter() - started, 3),
            "kb_ids": [], "llm_called": False,
        }
    system = f"{SYSTEM_RULES}\n\nKNOWLEDGE BASE:\n{format_context(entries)}"
    result = client(system, question)
    return {
        "question": question, "answer": result["answer"],
        "input_tokens": result.get("input_tokens", 0),
        "output_tokens": result.get("output_tokens", 0),
        "latency_s": round(time.perf_counter() - started, 3),
        "kb_ids": [entry["id"] for entry in entries], "llm_called": True,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Ask Brew Buddy (configure the provider key and LLM_MODEL)")
    parser.add_argument("question")
    args = parser.parse_args()
    print(json.dumps(answer(args.question), ensure_ascii=False, indent=2))
