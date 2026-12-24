"""Safe payment lookup and review tools."""

import json
import re
from typing import Any

from langchain_core.tools import tool
from app.tools.database_tool import _load_records

_IDENTIFIER = re.compile(r"^[A-Za-z0-9_-]{1,100}$")


def _validated_id(value: Any, label: str) -> tuple[str | None, str | None]:
    if not isinstance(value, str):
        return None, json.dumps({"status": "error", "code": "invalid_input", "message": f"{label} must be text."})
    value = value.strip()
    if not value:
        return None, json.dumps({"status": "error", "code": "invalid_input", "message": f"{label} is required."})
    if not _IDENTIFIER.fullmatch(value):
        return None, json.dumps({"status": "error", "code": "invalid_input", "message": f"{label} must be 1–100 letters, numbers, underscores, or hyphens."})
    return value, None


@tool
def check_payment_status(payment_id: Any) -> str:
    """Retrieve payment details using a payment ID."""

    payment_id, error = _validated_id(payment_id, "Payment ID")
    if error:
        return error

    records = _load_records("payments")

    matches = [
        record for record in records
        if record.get("payment_id", "").strip() == payment_id
    ]

    return json.dumps(matches[:5], ensure_ascii=False)


@tool
def prepare_payment_review(invoice_id: Any) -> str:
    """Prepare an invoice payment review without executing a payment."""

    invoice_id, error = _validated_id(invoice_id, "Invoice ID")
    if error:
        return error

    invoices = _load_records("invoices")
    payments = _load_records("payments")

    invoice_matches = [
        record for record in invoices
        if record.get("invoice_id", "").strip() == invoice_id
    ]

    if not invoice_matches:
        return json.dumps({
            "status": "not_found",
            "invoice_id": invoice_id,
        })

    related_payments = [
        record for record in payments
        if record.get("invoice_id", "").strip() == invoice_id
    ]

    return json.dumps({
        "status": "review_prepared",
        "invoice": invoice_matches[0],
        "payments": related_payments,
        "payment_executed": False,
    }, ensure_ascii=False)
