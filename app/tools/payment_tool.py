"""Safe payment lookup and review tools."""

import json

from langchain_core.tools import tool
from app.tools.database_tool import _load_records


@tool
def check_payment_status(payment_id: str) -> str:
    """Retrieve payment details using a payment ID."""

    payment_id = payment_id.strip()

    if not payment_id:
        return "[]"

    records = _load_records("payments")

    matches = [
        record for record in records
        if record.get("payment_id", "").strip() == payment_id
    ]

    return json.dumps(matches[:5], ensure_ascii=False)


@tool
def prepare_payment_review(invoice_id: str) -> str:
    """Prepare an invoice payment review without executing a payment."""

    invoice_id = invoice_id.strip()

    if not invoice_id:
        return json.dumps({
            "status": "error",
            "message": "Invoice ID is required.",
        })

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