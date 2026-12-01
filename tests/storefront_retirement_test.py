#!/usr/bin/env python3
"""Regression checks for the paused legacy Omniverse storefront."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    "index.html",
    "production-catalog.html",
    "funding.html",
    "supreme-marking-hub.html",
    "products/1000-digital-product-factory.html",
)
FORBIDDEN = (
    "upi://pay",
    "paypal.me/",
    "paytm.me/",
    "wa.me/",
    "mailto:",
    "9622254967@ptyes",
    "sainirampaul60@gmail.com",
    "₹193",
    "₹89",
)


def main() -> int:
    errors: list[str] = []
    for relative in PAGES:
        path = ROOT / relative
        if not path.is_file():
            errors.append(f"Missing retired storefront page: {relative}")
            continue
        source = path.read_text(encoding="utf-8").casefold()
        if "noindex,nofollow" not in source:
            errors.append(f"{relative} must be noindex,nofollow")
        if "कोई order, enquiry या payment स्वीकार नहीं किया जाता".casefold() not in source:
            errors.append(f"{relative} must state that order/enquiry/payment is disabled")
        for token in FORBIDDEN:
            if token.casefold() in source:
                errors.append(f"{relative} still exposes legacy payment/contact data: {token}")

    try:
        items = json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))
        if items != []:
            errors.append("data/items.json must be a valid empty list")
    except Exception as exc:
        errors.append(f"data/items.json is not valid JSON: {exc}")

    for relative in ("data/production-heartbeat.json", "data/production-queue.json"):
        try:
            status = json.loads((ROOT / relative).read_text(encoding="utf-8"))
            if status.get("status") != "PAUSED":
                errors.append(f"{relative} must be PAUSED")
            if status.get("payment_enabled") is not False:
                errors.append(f"{relative} must disable payment")
            if status.get("dispatch_enabled") is not False:
                errors.append(f"{relative} must disable dispatch")
        except Exception as exc:
            errors.append(f"{relative} is not valid JSON: {exc}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8").casefold()
    for token in ("9622254967@ptyes", "sainirampaul60@gmail.com", "paypal.me/", "upi://pay"):
        if token in readme:
            errors.append(f"README.md still contains legacy payment identifier/link: {token}")

    qr = (ROOT / "assets/funding-upi-qr.svg").read_text(encoding="utf-8")
    if "PAYMENTS PAUSED" not in qr or "qr code" in qr.casefold():
        errors.append("Legacy UPI QR asset must be a disabled notice, not a payment QR")

    if errors:
        print("STOREFRONT RETIREMENT CHECK: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("STOREFRONT RETIREMENT CHECK: PASS")
    print("Legacy storefront routes, data feeds, payment assets, and dispatch state remain paused.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
