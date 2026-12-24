"""Invoice document lookup tools."""

import json
import re
from typing import Any

from langchain_core.tools import tool
from app.tools.database_tool import _load_records


@tool
def find_invoice_document(invoice_id: Any) -> str:
    """Find the document reference associated with an invoice ID."""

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
                "status": "found",
                "invoice_id": invoice_id,
                "invoice_number": invoice.get("invoice_number"),
                "invoice_file": invoice.get("invoice_file"),
                "invoice_date": invoice.get("invoice_date"),
                "vendor_id": invoice.get("vendor_id"),
            }, ensure_ascii=False)

    return json.dumps({
        "status": "not_found",
        "invoice_id": invoice_id,
    })
