# Daily Brew Brew Buddy

An incremental implementation of the Associate Software Engineer take-home assignment.

## Modules

1. **Knowledge base and retrieval** (current): structured product/support facts and a dependency-free top-3 retriever.
2. **Assistant and evaluation**: preserve the provided baseline, add the optimized assistant, a 15-question set, and honest comparison measurements.
3. **Part A product page and app integration** (current): mobile-first product page, date-gated offer, Python JSON API, and Brew Buddy chat widget.
4. **Part C support tool**: local demo order lookup, support ticket handoff, and an internal support dashboard.
5. **Submission materials**: evaluation, answer review, AI notes, AI work log, and walkthrough guide.

Part B is mandatory. Part A is the selected second project track. Part C was added as an extra demo module. The app does not take real payments or send messages to a real support team.

## Why Python

The brief includes a Python baseline and names Python as an easy option. Using it lets us preserve that baseline directly and run the retrieval, assistant, and evaluation scripts with the standard library; no framework or package install is needed. TypeScript/Node would also work, but would require translating the supplied baseline and choosing a project setup before improving it.

## Run the current modules

```sh
python3 retrieval.py "How do I make cold brew at home?"
python3 -m unittest discover -s tests
```

The retriever sends at most three relevant KB entries downstream. When it finds no overlap, it returns no context so the assistant can give the assignment's safe fallback. No API key or third-party package is required for the tests or product page.

### Assistant and evaluation

The baseline sends all 18 entries; the optimized assistant sends at most three and skips the model call when retrieval finds nothing. For a live evaluation, put provider settings in `.env` or export the three variables in your shell (keep the key private), then run:

```sh
export LLM_BASE_URL="https://api.openai.com/v1"
export LLM_MODEL="your-model-name"
export LLM_API_KEY="your-key"
python3 assistant.py "How do I make cold brew at home?"
.venv/bin/python eval/run_eval.py
```

The completed run made 30 live requests (15 questions against each version) using `gemini-3.5-flash-lite`. Raw responses and token counts are saved locally in `eval/results-gemini-3.5-flash-lite.json` (ignored by Git so provider output and incidental details stay local). The question-by-question human review is committed in [`eval/answer_review.md`](eval/answer_review.md). Cost uses Google's published standard rates of $0.30 per million input tokens and $2.50 per million output tokens, multiplied by 1,000 questions and converted at ₹92.194/USD (ECB reference, 14 Dec 2026). This is an estimate; actual billing and available free quota depend on the Google AI Studio project. See [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) and [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits).

Storefront chat questions, answers, provider errors, and support handoffs are appended locally to `eval/manual_chat_results.jsonl` (ignored by Git because conversations may contain customer details). These manual runs are separate from the baseline-versus-optimized evaluation. Two historical exchanges supplied in the project conversation were backfilled locally; earlier browser messages that were not shared and were not persisted by the old app cannot be recovered.

For Google Gemini, set the three LLM values in `.env` to a Gemini API key from Google AI Studio, `LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/`, and a model ID with quota available in your project. The current configured model is `gemini-3.1-flash-lite`; the completed evaluation below used `gemini-3.5-flash-lite`. Gemini's OpenAI-compatible endpoint is used, so the same assistant and evaluation scripts can run with either provider. Free-tier model access and request quotas depend on current Google AI Studio eligibility and limits; check the [Gemini API rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) and [model list](https://ai.google.dev/gemini-api/docs/models) before running the evaluation. Free-tier prompts may be used to improve Google's products, so use only the assignment's fictional data.

| Version | Model | Avg input tokens/question | Avg output tokens/question | Est. cost / 1,000 questions (₹) | Avg latency (s) | Good answers / 15 |
|---|---|---:|---:|---:|---:|---:|
| Baseline | gemini-3.5-flash-lite | 829.6 | 50.1 | 34.49 | 3.80 | 15/15 |
| Optimized (Mine) | gemini-3.5-flash-lite | 224.6 | 28.6 | 12.81 | 3.59 | 14/15 |

The optimized assistant reduced average input tokens by 72.9% and estimated cost per 1,000 questions by 62.9%. It did not match baseline answer coverage: it omitted the 2–6°C storage condition in one answer. Latency is the arithmetic mean of the 15 successful calls per version; all 30 calls succeeded. The review uses the listed expected facts as the grading rubric, with equivalent wording accepted.

## Run the full web project

Requirements: Python 3.10 or newer. Flask serves the page and API. Bootstrap 5.3 is loaded from its CDN, so internet access is needed to fetch Bootstrap styling; Node/npm is not needed to run the app.

From the project folder, create a virtual environment and install the dependency once:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Then start the app:

```sh
.venv/bin/python app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Press Ctrl+C in the terminal to stop the server. The storefront, product data, offers, and page layout work without an LLM key. To use live Brew Buddy responses, put your provider settings in the private `.env` file and restart the app. Do not paste the key into source files or share `.env`.

The Flask server exposes `GET /api/products`, `GET /api/offers`, `POST /api/chat`, and support routes under `/api/support/`; `/health` is a simple health check. The storefront is in `templates/index.html`; open `/support` for the internal support demo. The support desk searches orders by phone, order ID, or AWB; shows customer orders newest first; creates a local ticket when a chat user submits a valid order ID; suggests editable replies; flags duplicate open tickets and shipments older than seven days; and lets staff copy a reply or resolve a ticket. Replies are not sent to customers by this demo.

The support dataset uses fictional records in `data/orders.csv` (1,000 rows) and `data/tickets.csv`. Search accepts partial, case-insensitive matches for customer names, phone numbers, order IDs, and AWBs, updates as the user types, and shows matching customers' orders grouped newest first. Resolving an open ticket asks for confirmation; resolved tickets stay visible in history and can be reopened. Rebuild the deterministic sample orders with `.venv/bin/python scripts/generate_orders.py`. Search currently scans this small CSV; for 100,000+ orders, move records to SQLite and index `order_id`, `awb`, `customer_phone`, and `customer_name`. The frontend is in `templates/` and `static/`, with responsive Bootstrap layout and CSS media queries for phones, tablets, and desktop. Product and promotion content lives in `data/`; the offer appears only between its configured start and end dates in `data/offers.json`. The “Add to bag” button is a UI interaction preview; checkout and payment are outside this assignment scope.

## Submission help

[`AI_NOTES.md`](AI_NOTES.md) records AI-assisted decisions and corrections. [`ai-logs/SESSION_LOG.md`](ai-logs/SESSION_LOG.md) is a sanitized work log; it does not contain API keys or claim to be a raw chat export. The [five-minute walkthrough guide](docs/recording_walkthrough.md) explains what to show and what to say while recording.

To run the tests:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

If you want to change the catalog, edit `data/products.json`; edit `data/offers.json` for promo text, code, and dates. No frontend code change is needed for those content updates.
