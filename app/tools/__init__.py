"""Registered tools for the SMB Vendor Bill Processing Agent."""

from app.tools.example_tool import lookup_record, send_message
from app.tools.database_tool import database_lookup, search_records
from app.tools.messaging_tool import prepare_vendor_message
from app.tools.payment_tool import check_payment_status, prepare_payment_review
from app.tools.calendar_tool import get_invoice_reminders, prepare_invoice_reminder
from app.tools.document_tool import find_invoice_document


TOOLS = [
    lookup_record,
    send_message,
    database_lookup,
    search_records,
    prepare_vendor_message,
    check_payment_status,
    prepare_payment_review,
    get_invoice_reminders,
    prepare_invoice_reminder,
    find_invoice_document,
]

# Real-world actions require human approval.
NEEDS_APPROVAL = {"send_message"}