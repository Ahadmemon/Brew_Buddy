# Five-minute Brew Buddy walkthrough

Record your screen with Loom or another screen recorder. Keep the project terminal and browser visible. This script explains the project in plain language; you can read it while recording. The Gemini key is private, so do not show `.env` or paste its contents into the video.

## Before recording

From the project folder, start the site:

```sh
.venv/bin/python app.py
```

Open `http://127.0.0.1:8000` in your browser. If the server is not already running, run the command above and leave that terminal open. The demo page works without asking the model a question; live chat requires the private local `.env` settings.

## Script and actions

### 0:00–0:40 — Introduce the problem

**Say:** “This is Brew Buddy, a demo coffee storefront and support assistant. It helps answer common questions about brewing, products, delivery, and offers. The assignment also asks us to compare a supplied baseline assistant with an optimized version that retrieves only relevant knowledge.”

**Show:** The homepage and product cards.

### 0:40–1:25 — Show the storefront

**Say:** “Product and offer details come from JSON data files, so content can be changed without rewriting the page. The layout adjusts for desktop and mobile screens. The cart button is a UI demonstration; it does not take payment.”

**Show:** Scroll through product cards and the offer. Optionally resize the browser narrower to show the responsive layout.

### 1:25–2:15 — Ask Brew Buddy a product question

**Say:** “The assistant uses a small knowledge base in `kb/`. For a supported question, it retrieves relevant entries and answers from those facts. For an unsupported question, it can say it does not know instead of inventing a product fact.”

**Show:** Ask “How do I make cold brew at home?” If live model access is unavailable, say the API is optional for the storefront and point to the KB and testable assistant code instead. Never show the `.env` file or key.

### 2:15–3:10 — Show the support demo

**Say:** “The support desk uses fictional order data. Staff can search by order number, phone, or tracking number, review the matching order, and handle a local ticket. The demo does not send a message to a real support team.”

**Show:** Open `http://127.0.0.1:8000/support`, search for `DB10231`, then show the order/ticket information and editable suggested reply. Avoid presenting the sample records as real customers.

### 3:10–4:15 — Explain the assistant comparison

**Say:** “The evaluation runs the same 15 questions against both assistants. In this run, baseline answered 15 of 15 expected points and the optimized assistant answered 14 of 15. The optimized version used fewer tokens and had a lower estimated cost, but it missed one storage detail: the 2–6°C refrigeration condition. I recorded that as a miss.”

**Show:** `eval/answer_review.md`, then the metrics table in `README.md`. Do not open the ignored raw result file or `.env` during the recording.

### 4:15–5:00 — Close with how to run it

**Say:** “The project runs with Python. The Flask app serves the storefront and local support demo; the assistant uses the product knowledge base and can call Gemini when configured. The tests run with `python3 -m unittest discover -s tests`. The main next step is improving answer coverage for storage conditions and evaluating against a larger question set.”

**Show:** README run instructions, then end the recording.

## Recording checklist

- Keep the API key and `.env` contents off-screen.
- Say clearly that orders and support records are fictional and checkout is not connected to payment.
- Show the evaluation's 14/15 result and its storage-condition miss honestly.
- Aim for about five minutes; the time ranges above are a guide, not a requirement to speak quickly.
