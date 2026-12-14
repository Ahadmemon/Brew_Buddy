"""Create the assignment's deterministic, fictional 1,000-order CSV dataset."""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "orders.csv"
FIELDS = [
    "order_id", "customer_phone", "customer_name", "created_at", "status",
    "courier", "awb", "pincode", "items", "total",
]

SAMPLES = [
    ["DB10231", "9876500011", "Asha R", "2026-11-20T10:12:00", "shipped", "Delhivery", "DL883201", "560034", "Cold Brew 6-pack x1", "540"],
    ["DB10232", "9876500022", "Rohit K", "2026-11-21T14:40:00", "delivered", "BlueDart", "BD772110", "400050", "Beans 250g x2", "798"],
    ["DB10233", "9876500011", "Asha R", "2026-11-25T09:05:00", "packed", "", "", "560034", "Instant Coffee x3", "747"],
    ["DB10234", "9876500033", "Meera S", "2026-11-18T18:22:00", "returned", "Delhivery", "DL883355", "110017", "Cold Brew 6-pack x1", "540"],
]

FIRST_NAMES = ["Aarav", "Diya", "Kabir", "Anaya", "Ishaan", "Sara", "Vivaan", "Mira", "Arjun", "Tara", "Reyansh", "Aadhya", "Rohan", "Kiara", "Dev", "Nisha"]
INITIALS = list("BCDEFGHJKLMNPQRSTU")
NAMES = [f"{first} {initial}" for first in FIRST_NAMES for initial in INITIALS]
ITEMS = [("Cold Brew 6-pack x1", 540), ("Beans 250g x2", 798), ("Instant Coffee x3", 747), ("Hazelnut Cold Brew 6-pack x1", 570)]
PIN_CODES = ["560034", "400050", "110017", "700091", "411001", "600042", "500081", "302017"]
COURIERS = ["Delhivery", "BlueDart", "Ecom Express"]
STATUSES = ["packed", "shipped", "delivered", "returned"]


def build_rows() -> list[list[str]]:
    rows = list(SAMPLES)
    start = datetime(2026, 11, 18, 9, 0)
    for number in range(10235, 11231):
        offset = number - 10235
        customer = offset % len(NAMES)
        item, total = ITEMS[offset % len(ITEMS)]
        status = STATUSES[offset % len(STATUSES)]
        created = start + timedelta(hours=(offset * 7) % (27 * 24), minutes=(offset * 13) % 60)
        courier = COURIERS[offset % len(COURIERS)] if status in {"shipped", "delivered", "returned"} else ""
        awb = f"{('DL', 'BD', 'EC')[offset % 3]}{884000 + offset}" if courier else ""
        rows.append([
            f"DB{number}", f"987650{100 + customer:04d}", NAMES[customer],
            created.isoformat(timespec="minutes"), status, courier, awb,
            PIN_CODES[offset % len(PIN_CODES)], item, str(total),
        ])
    return rows


def main() -> None:
    rows = build_rows()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} fictional orders to {OUTPUT}")


if __name__ == "__main__":
    main()
