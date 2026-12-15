"""Flask application serving the Daily Brew page and Brew Buddy API."""

from __future__ import annotations

import json
import os
from datetime import date, datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from assistant import answer
from chat_log import append_chat_record
from support import OrderNotFoundError, SupportError, create_ticket, get_order_flags, list_open_tickets, list_resolved_tickets, reopen_ticket, resolve_ticket, search_orders

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024


def load_local_env() -> None:
    """Load simple KEY=VALUE lines from .env without overriding shell settings."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def json_data(filename: str):
    return json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))


def active_offers(today: date | None = None) -> list[dict]:
    current = today or date.today()
    return [
        offer for offer in json_data("offers.json")
        if date.fromisoformat(offer["startDate"]) <= current <= date.fromisoformat(offer["endDate"])
    ]


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/support")
def support_dashboard():
    return render_template("support.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/products")
def products():
    return jsonify(json_data("products.json"))


@app.get("/api/offers")
def offers():
    return jsonify(active_offers())


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Send a valid JSON message."), 400
    message = payload.get("message")
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Enter a message first."), 400
    question = message.strip()
    if len(question) > 1000:
        return jsonify(error="Please keep your message under 1,000 characters."), 400
    try:
        result = answer(question)
        append_chat_record({"source": "storefront_chat", "status": "answered", **result})
        return jsonify(result)
    except RuntimeError as exc:
        append_chat_record({
            "source": "storefront_chat", "status": "provider_error",
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "question": question, "error": str(exc),
        })
        return jsonify(error=str(exc)), 503


@app.get("/api/support/orders")
def support_orders():
    query = request.args.get("query", "").strip()
    if not query or len(query) > 100:
        return jsonify(error="Enter part of an order ID, AWB, phone number, or customer name."), 400
    return jsonify(orders=search_orders(query))


@app.get("/api/support/tickets")
def support_tickets():
    return jsonify(tickets=list_open_tickets(), resolved_tickets=list_resolved_tickets(), flagged_orders=get_order_flags())


@app.post("/api/support/tickets")
def support_create_ticket():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Send a valid JSON support request."), 400
    order_id = payload.get("order_id")
    message = payload.get("message")
    if not isinstance(order_id, str) or not isinstance(message, str):
        return jsonify(error="An order ID and a short description are required."), 400
    try:
        ticket = create_ticket(order_id, message)
    except OrderNotFoundError as exc:
        return jsonify(error=str(exc)), 404
    except SupportError as exc:
        return jsonify(error=str(exc)), 400
    append_chat_record({
        "source": "support_handoff", "status": "ticket_created",
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "question": ticket["message"], "answer": "Your support request has been recorded.",
        "order_id": ticket["order_id"], "ticket_id": ticket["ticket_id"],
    })
    return jsonify(ticket=ticket, message="Your support request has been recorded."), 201


@app.post("/api/support/tickets/<ticket_id>/resolve")
def support_resolve_ticket(ticket_id: str):
    if not resolve_ticket(ticket_id):
        return jsonify(error="Open ticket not found."), 404
    return jsonify(status="resolved", ticket_id=ticket_id)


@app.post("/api/support/tickets/<ticket_id>/reopen")
def support_reopen_ticket(ticket_id: str):
    if not reopen_ticket(ticket_id):
        return jsonify(error="Resolved ticket not found."), 404
    return jsonify(status="open", ticket_id=ticket_id)


@app.errorhandler(RequestEntityTooLarge)
def request_too_large(_error):
    return jsonify(error="Message must be under 8 KB."), 413


def main() -> None:
    load_local_env()
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    endpoint = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("GROQ_MODEL") if "api.groq.com" in endpoint else os.getenv("LLM_MODEL", "(missing)")
    print(f"Daily Brew is running at http://{host}:{port} (Ctrl+C to stop)")
    print(f"Assistant provider: {endpoint} | model: {model}")
    app.run(host=host, port=port, debug=False, threaded=True)


if __name__ == "__main__":
    main()
