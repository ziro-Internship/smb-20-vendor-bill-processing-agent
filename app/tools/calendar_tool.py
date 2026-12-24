"""Calendar and invoice due-date reminder tools."""

import json
import re
from typing import Any
from datetime import date

from langchain_core.tools import tool
from app.tools.database_tool import _load_records


@tool
def get_invoice_reminders() -> str:
    """Find invoices with upcoming or overdue due dates."""

    invoices = _load_records("invoices")
    today = date.today()
    reminders = []

    for invoice in invoices:
        due_date = invoice.get("due_date", "").strip()

        if not due_date:
            continue

        try:
            due = date.fromisoformat(due_date)
        except ValueError:
            continue

        days_remaining = (due - today).days

        if days_remaining <= 7:
            reminders.append({
                "invoice_id": invoice.get("invoice_id"),
                "vendor_id": invoice.get("vendor_id"),
                "due_date": due_date,
                "days_remaining": days_remaining,
                "status": "overdue" if days_remaining < 0 else "upcoming",
            })

    return json.dumps(reminders[:50], ensure_ascii=False)


@tool
def prepare_invoice_reminder(invoice_id: Any) -> str:
    """Prepare a calendar reminder for an invoice without creating an event."""

    if not isinstance(invoice_id, str):
        return json.dumps({"status": "error", "code": "invalid_input", "message": "Invoice ID must be text."})
    invoice_id = invoice_id.strip()
    if not invoice_id:
        return json.dumps({
            "status": "error",
            "code": "invalid_input", "message": "Invoice ID is required.",
        })
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", invoice_id):
        return json.dumps({"status": "error", "code": "invalid_input", "message": "Invoice ID is malformed or too long."})

    invoices = _load_records("invoices")

    for invoice in invoices:
        if invoice.get("invoice_id", "").strip() == invoice_id:
            return json.dumps({
                "status": "reminder_prepared",
                "invoice_id": invoice_id,
                "due_date": invoice.get("due_date"),
                "vendor_id": invoice.get("vendor_id"),
                "calendar_event_created": False,
            }, ensure_ascii=False)

    return json.dumps({
        "status": "not_found",
        "invoice_id": invoice_id,
    })
