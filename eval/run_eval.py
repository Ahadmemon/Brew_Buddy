"""Run the 15-question live evaluation and save raw answers and token metrics."""

from __future__ import annotations

import json
import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from assistant import answer as optimized_answer
from baseline import answer as baseline_answer
from app import load_local_env


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the live Brew Buddy comparison")
    parser.add_argument("--output", default="eval/results.json", help="Checkpoint file for this model run")
    args = parser.parse_args()
    load_local_env()
    questions = json.loads((ROOT / "eval/questions.json").read_text(encoding="utf-8"))
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("GROQ_MODEL") or os.getenv("LLM_MODEL", "(missing)")
    metadata = {"base_url": base_url, "model": model}
    all_results = {"_meta": metadata, "baseline": [], "optimized": []}
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    if output.exists():
        saved = json.loads(output.read_text(encoding="utf-8"))
        previous_meta = saved.get("_meta")
        if previous_meta and previous_meta != metadata:
            raise SystemExit(
                f"This checkpoint uses {previous_meta.get('model')} at {previous_meta.get('base_url')}. "
                f"Run this model to a separate file with --output. Current model: {model}."
            )
        if not previous_meta and any(saved.get(name) for name in ("baseline", "optimized")):
            raise SystemExit("This legacy checkpoint has no model metadata. Choose a new --output file to avoid mixing models.")
        for name in all_results:
            if name != "_meta":
                all_results[name] = saved.get(name, [])
    output.parent.mkdir(parents=True, exist_ok=True)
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
    try:
        output_display = str(output.relative_to(ROOT))
    except ValueError:
        output_display = str(output)
    print(f"Saved raw responses to {output_display}")
    for name in ("baseline", "optimized"):
        results = all_results[name]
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
