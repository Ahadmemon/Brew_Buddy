"""Assignment baseline: sends the entire knowledge base with every question."""

from __future__ import annotations

import time

from assistant import call_llm, format_context
from retrieval import load_kb


def answer(question: str, *, client=call_llm) -> dict:
    knowledge = load_kb()
    prompt = (
        "You are Brew Buddy, the friendly assistant for Daily Brew coffee.\n"
        "Answer ONLY using the knowledge base below. If the answer is not in it, "
        "say you are not sure and offer to connect the customer to support. "
        "Never give medical advice.\n\nKNOWLEDGE BASE:\n"
        f"{format_context(knowledge)}"
    )
    started = time.perf_counter()
    result = client(prompt, question)
    result["latency_s"] = round(time.perf_counter() - started, 3)
    result["question"] = question
    return result
