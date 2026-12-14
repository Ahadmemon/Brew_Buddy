"""Run the 15-question live evaluation and save raw answers and token metrics."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from assistant import answer as optimized_answer
from baseline import answer as baseline_answer
from app import load_local_env


def main() -> None:
    load_local_env()
    questions = json.loads((ROOT / "eval/questions.json").read_text(encoding="utf-8"))
    all_results = {"baseline": [], "optimized": []}
    output = ROOT / "eval/results.json"
    if output.exists():
        saved = json.loads(output.read_text(encoding="utf-8"))
        for name in all_results:
            all_results[name] = saved.get(name, [])
    for name, responder in (("baseline", baseline_answer), ("optimized", optimized_answer)):
        print(f"Running {name} on {len(questions)} questions...")
        for index, item in enumerate(questions, start=1):
            question = item["question"]
            existing = next((row for row in all_results[name] if row["question"] == question), None)
            if existing and not existing.get("error"):
                print(f"  {name} {index}/{len(questions)}: already completed; skipping", flush=True)
                continue
            started = time.perf_counter()
            try:
                result = responder(question)
            except RuntimeError as exc:
                result = {
                    "question": item["question"], "answer": "",
                    "input_tokens": 0, "output_tokens": 0,
                    "latency_s": round(time.perf_counter() - started, 3),
                    "error": str(exc),
                }
            result["expected"] = item["expected"]
            result["kind"] = item["kind"]
            all_results[name] = [row for row in all_results[name] if row["question"] != question]
            all_results[name].append(result)
            output.write_text(json.dumps(all_results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            state = f"failed: {result['error']}" if result.get("error") else f"{result['latency_s']:.2f}s"
            print(f"  {name} {index}/{len(questions)}: {state}", flush=True)
            if "HTTP 429 [RESOURCE_EXHAUSTED]" in result.get("error", ""):
                print("Gemini quota is exhausted. Results are checkpointed; rerun after the provider quota resets to resume.")
                return
    print(f"Saved raw responses to {output.relative_to(ROOT)}")
    for name, results in all_results.items():
        successful = [row for row in results if not row.get("error")]
        if not successful:
            print(f"{name}: no successful responses yet ({len(results)} failures)")
            continue
        avg_in = sum(row["input_tokens"] for row in successful) / len(successful)
        avg_out = sum(row["output_tokens"] for row in successful) / len(successful)
        avg_latency = sum(row["latency_s"] for row in successful) / len(successful)
        failures = len(results) - len(successful)
        print(f"{name}: avg input={avg_in:.1f}, avg output={avg_out:.1f}, avg latency={avg_latency:.2f}s, failures={failures}")
    print("Grade each response against its expected points, then record good answers in README.")


if __name__ == "__main__":
    main()
