"""CSV-backed demo order lookup and support-ticket handling."""

from __future__ import annotations

import csv
import json
import threading
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORDERS_FILE = ROOT / "data" / "orders.csv"
TICKETS_FILE = ROOT / "data" / "tickets.csv"
REPLIES_FILE = ROOT / "kb" / "support_replies.json"
ORDER_FIELDS = [
    "order_id", "customer_phone", "customer_name", "created_at", "status",
    "courier", "awb", "pincode", "items", "total",
]
TICKET_FIELDS = ["ticket_id", "customer_phone", "order_id", "created_at", "channel", "message", "status"]
_write_lock = threading.Lock()


class SupportError(ValueError):
    """Expected user-facing support request error."""


class OrderNotFoundError(SupportError):
    """The supplied order ID does not exist in the demo data."""


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def _write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def search_orders(query: str) -> list[dict[str, str]]:
    """Find partial order, AWB, phone, or customer-name matches.

    Matching orders are expanded to all orders for each matched customer so
    support staff can see the complete recent order history.
    """
    search = "".join(character for character in query.strip().casefold() if character.isalnum())
    if not search:
        return []
    orders = _read_csv(ORDERS_FILE)
    def normalize(value: str) -> str:
        return "".join(character for character in value.casefold() if character.isalnum())

    def matches(order: dict[str, str]) -> bool:
        fields = ("order_id", "awb", "customer_phone", "customer_name")
        return any(search in normalize(order.get(field, "")) for field in fields)

    matching = [order for order in orders if matches(order)]
    if not matching:
        return []
    phones = {order["customer_phone"] for order in matching}
    return sorted(
        (order for order in orders if order["customer_phone"] in phones),
        key=lambda order: order["created_at"], reverse=True,
    )


def _next_ticket_id(tickets: list[dict[str, str]]) -> str:
    prefix = "T" + datetime.now().strftime("%y%m%d")
    numbers = [int(ticket["ticket_id"][len(prefix):]) for ticket in tickets
               if ticket["ticket_id"].startswith(prefix) and ticket["ticket_id"][len(prefix):].isdigit()]
    return f"{prefix}{max(numbers, default=0) + 1:04d}"


def create_ticket(order_id: str, message: str, channel: str = "chat") -> dict[str, str]:
    """Create a real local support record after confirming the order exists."""
    order_id = order_id.strip().upper()
    message = " ".join(message.split())
    order = next((row for row in _read_csv(ORDERS_FILE) if row["order_id"].upper() == order_id), None)
    if order is None:
        raise OrderNotFoundError("I couldn't find that order ID. Check it and send it again (for example, DB10231).")
    if not message:
        raise SupportError("Tell us briefly what you need help with before I open a support ticket.")
    with _write_lock:
        tickets = _read_csv(TICKETS_FILE)
        ticket = {
            "ticket_id": _next_ticket_id(tickets),
            "customer_phone": order["customer_phone"],
            "order_id": order["order_id"],
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "channel": channel,
            "message": message[:500],
            "status": "open",
        }
        with TICKETS_FILE.open("a", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=TICKET_FIELDS)
            if stream.tell() == 0:
                writer.writeheader()
            writer.writerow(ticket)
    return {**ticket, "order_id": order["order_id"], "customer_name": order["customer_name"]}


def _list_tickets(status: str) -> list[dict[str, object]]:
    orders = _read_csv(ORDERS_FILE)
    tickets = _read_csv(TICKETS_FILE)
    replies = json.loads(REPLIES_FILE.read_text(encoding="utf-8"))
    selected_tickets = [ticket for ticket in tickets if ticket["status"].lower() == status]
    open_tickets = [ticket for ticket in tickets if ticket["status"].lower() == "open"]
    open_counts: dict[str, int] = {}
    for ticket in open_tickets:
        open_counts[ticket["customer_phone"]] = open_counts.get(ticket["customer_phone"], 0) + 1

    results = []
    order_by_id = {order["order_id"]: order for order in orders}
    for ticket in selected_tickets:
        customer_orders = sorted(
            (order for order in orders if order["customer_phone"] == ticket["customer_phone"]),
            key=lambda order: order["created_at"], reverse=True,
        )
        latest = customer_orders[0] if customer_orders else None
        requested_order = order_by_id.get(ticket.get("order_id", "")) or latest
        status = requested_order["status"].lower() if requested_order else "unknown"
        reply_template = replies.get(status, replies["unknown"])
        reply = reply_template.format(courier=requested_order["courier"], awb=requested_order["awb"]) if requested_order else reply_template
        results.append({
            **ticket,
            "latest_order": latest,
            "requested_order": requested_order,
            "suggested_reply": reply,
            "multiple_open_tickets": open_counts.get(ticket["customer_phone"], 0) > 1,
        })
    return sorted(results, key=lambda ticket: ticket["created_at"], reverse=True)


def list_open_tickets() -> list[dict[str, object]]:
    return _list_tickets("open")


def list_resolved_tickets() -> list[dict[str, object]]:
    return _list_tickets("resolved")


def _set_ticket_resolved(ticket_id: str, resolved: bool) -> bool:
    with _write_lock:
        tickets = _read_csv(TICKETS_FILE)
        found = False
        for ticket in tickets:
            expected_status = "open" if resolved else "resolved"
            if ticket["ticket_id"] == ticket_id and ticket["status"].lower() == expected_status:
                ticket["status"] = "resolved" if resolved else "open"
                found = True
        if found:
            _write_csv(TICKETS_FILE, TICKET_FIELDS, tickets)
        return found


def resolve_ticket(ticket_id: str) -> bool:
    return _set_ticket_resolved(ticket_id, True)


def reopen_ticket(ticket_id: str) -> bool:
    return _set_ticket_resolved(ticket_id, False)


def get_order_flags(now: datetime | None = None) -> list[dict[str, str]]:
    """Return shipped orders at least 8 days old that are not delivered."""
    current = now or datetime.now()
    flagged = []
    for order in _read_csv(ORDERS_FILE):
        if order["status"].lower() != "shipped":
            continue
        created = datetime.fromisoformat(order["created_at"])
        if (current - created).days > 7:
            flagged.append(order)
    return flagged
