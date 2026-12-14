"""Small, dependency-free keyword retriever for Brew Buddy's knowledge base."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

KB_PATH = Path(__file__).parent / "kb" / "entries.json"
STOPWORDS = {
    "a", "an", "and", "are", "at", "can", "do", "does", "for", "from",
    "daily", "how", "i", "in", "is", "it", "long", "me", "my", "of", "on", "the", "to",
    "was", "what", "when", "where", "with", "you", "your",
}
HINGLISH_ALIASES = {
    "mujhe": "", "ghar": "home", "kaise": "how", "banana": "make",
    "chahiye": "", "kitne": "how many", "din": "days", "tak": "",
    "theek": "lasts", "rehta": "lasts", "kholne": "opened", "ke": "",
    "baad": "after", "hai": "", "karna": "make",
}
TERM_ALIASES = {
    "brewing": "brew", "brewed": "brew", "steeped": "steep", "steeping": "steep",
}


def load_kb(path: Path = KB_PATH) -> list[dict[str, Any]]:
    """Load and minimally validate the JSON knowledge base."""
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise ValueError("Knowledge base must be a JSON list")
    seen: set[str] = set()
    for entry in entries:
        if not all(key in entry for key in ("id", "topic", "text")):
            raise ValueError("Each KB entry needs id, topic, and text")
        if entry["id"] in seen:
            raise ValueError(f"Duplicate KB id: {entry['id']}")
        seen.add(entry["id"])
    return entries


def _terms(text: str) -> set[str]:
    normalized = text.lower()
    for source, target in HINGLISH_ALIASES.items():
        normalized = re.sub(rf"\b{source}\b", target, normalized)
    terms = {term for term in re.findall(r"[a-z0-9]+", normalized) if term not in STOPWORDS}
    return {TERM_ALIASES.get(term, term) for term in terms}


def retrieve(question: str, entries: list[dict[str, Any]] | None = None, limit: int = 3) -> list[dict[str, Any]]:
    """Return up to `limit` relevant entries, ranked by simple IDF-weighted overlap.

    Returning an empty list is intentional: callers should use a safe fallback
    instead of sending unrelated facts to the model.
    """
    if limit < 1:
        return []
    kb = entries if entries is not None else load_kb()
    query_terms = _terms(question)
    if not query_terms:
        return []

    tokenized = [_terms(f"{entry['topic']} {entry['text']}") for entry in kb]
    document_frequency = {
        term: sum(term in doc for doc in tokenized) for term in query_terms
    }
    scored = []
    for entry, doc_terms in zip(kb, tokenized):
        overlap = query_terms & doc_terms
        if overlap:
            score = sum(1 + (len(kb) / (1 + document_frequency[term])) for term in overlap)
            scored.append((score, entry["id"], entry))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [entry for _, _, entry in scored[:limit]]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Search the Brew Buddy knowledge base")
    parser.add_argument("question", help="Customer question to search for")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(retrieve(args.question, limit=args.limit), ensure_ascii=False, indent=2))
