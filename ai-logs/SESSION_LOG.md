# Sanitized AI work log

This is a concise project work log, not a raw chat transcript. It contains no API key or private environment values.

## Work completed

- Preserved the assignment's `baseline.py` and built a small knowledge base with a standard-library retriever and optimized assistant.
- Added a responsive Flask/Bootstrap product page and a local support desk backed by fictional orders and tickets.
- Added a 15-question evaluation runner that records model/provider metadata and saves each answer as it completes.
- Ran all 15 questions against baseline and optimized Brew Buddy using Gemini `gemini-3.5-flash-lite` on 15 Dec 2026. All 30 provider requests succeeded.
- Manually reviewed every answer against the expected points. Baseline scored 15/15; optimized scored 14/15 because one answer omitted cold brew storage temperature.
- Recorded token averages, estimated cost, latency, and the answer-level review in the README and `eval/answer_review.md`.
- Prepared `AI_NOTES.md` with implementation mistakes, fixes, and the remaining model limitation.

## Files to inspect

- Evaluation questions and grading expectations: `eval/questions.json`
- Human answer review: `eval/answer_review.md`
- README metrics: `README.md`
- AI decisions and corrections: `AI_NOTES.md`
- Five-minute demo instructions: `docs/recording_walkthrough.md`

The raw model output is saved locally as `eval/results-gemini-3.5-flash-lite.json` and is excluded from Git. A separate local manual chat log is also ignored because it may contain conversation details.
