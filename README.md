# Daily Brew Brew Buddy

An incremental implementation of the Associate Software Engineer take-home assignment.

## Modules

1. **Knowledge base and retrieval** (current): structured product/support facts and a dependency-free top-3 retriever.
2. **Assistant and evaluation**: preserve the provided baseline, add the optimized assistant, a 15-question set, and honest comparison measurements.
3. **Part A product page and app integration** (current): mobile-first product page, date-gated offer, Python JSON API, and Brew Buddy chat widget.
4. **Part C support tool**: local demo order lookup, support ticket handoff, and an internal support dashboard.
5. **Submission polish**: decisions, AI notes, full evaluation run, and walkthrough preparation.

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

The evaluation makes 30 live requests (15 questions against each version), saves each response as it completes, and writes raw outputs to `eval/results.json`. It resumes successful rows and stops on Gemini quota exhaustion; rerun after the quota resets. Review each answer against its `expected` points and enter the honest good-answer counts below. Cost is calculated as `(input tokens × input price + output tokens × output price) / 1,000,000`; use the chosen model's published per-million token rates and convert to INR using the exchange rate on the measurement date. No quality scores are included until the answers are reviewed.

Storefront chat questions, answers, provider errors, and support handoffs are appended locally to `eval/manual_chat_results.jsonl` (ignored by Git because conversations may contain customer details). These manual runs are separate from the baseline-versus-optimized evaluation. Two historical exchanges supplied in the project conversation were backfilled locally; earlier browser messages that were not shared and were not persisted by the old app cannot be recovered.

For Google Gemini, replace the three LLM values in `.env` with a Gemini API key from Google AI Studio, `LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/`, and `LLM_MODEL=gemini-3.8-flash`. Gemini's OpenAI-compatible endpoint is used, so the same assistant and evaluation scripts can run with either provider. Free-tier model access and request quotas depend on current Google AI Studio eligibility and limits; check the [Gemini API pricing page](https://ai.google.dev/gemini-api/docs/pricing) before running the evaluation. Free-tier prompts may be used to improve Google's products, so use only the assignment's fictional data.

| Version | Avg input tokens | Avg output tokens | Est. cost / 1,000 questions (₹) | Avg latency (s) | Good answers / 15 |
|---|---:|---:|---:|---:|---:|
| Baseline | Pending live run | Pending | Pending | Pending | Pending manual review |
| Mine | Pending live run | Pending | Pending | Pending | Pending manual review |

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

The support dataset uses fictional records in `data/orders.csv` (1,000 rows) and `data/tickets.csv`. Rebuild the deterministic sample orders with `.venv/bin/python scripts/generate_orders.py`. Search currently scans this small CSV; for 100,000+ orders, move records to SQLite and index `order_id`, `awb`, and `customer_phone`. The frontend is in `templates/` and `static/`, with responsive Bootstrap layout and CSS media queries for phones, tablets, and desktop. Product and promotion content lives in `data/`; the offer appears only between its configured start and end dates in `data/offers.json`. The “Add to bag” button is a UI interaction preview; checkout and payment are outside this assignment scope.

To run the tests:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

If you want to change the catalog, edit `data/products.json`; edit `data/offers.json` for promo text, code, and dates. No frontend code change is needed for those content updates.
