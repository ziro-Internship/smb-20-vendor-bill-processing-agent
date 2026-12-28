
import json
import pytest

from app.tools.example_tool import lookup_record, send_message
from app.tools.database_tool import database_lookup, search_records
from app.tools.messaging_tool import prepare_vendor_message
from app.tools.payment_tool import check_payment_status, prepare_payment_review
from app.tools.calendar_tool import get_invoice_reminders, prepare_invoice_reminder
from app.tools.document_tool import find_invoice_document


# Day 6 tests

def test_lookup_finds_by_city():
    hits = json.loads(lookup_record.invoke({"query": "Hyderabad"}))
    assert hits
    assert all(h["city"] == "Hyderabad" for h in hits)
    assert len(hits) <= 5


def test_lookup_empty_query_returns_nothing():
    assert lookup_record.invoke({"query": "  "}) == "[]"


def test_send_message_is_demo_only():
    assert "(demo)" in send_message.invoke({"to": "Ravi", "text": "hello"})


def test_send_message_rejects_empty_recipient_or_message():
    for args in (
        {"to": " ", "text": "hello"},
        {"to": "Ravi", "text": "  "},
    ):
        result = json.loads(send_message.invoke(args))
        assert result["status"] == "error"
        assert result["code"] == "invalid_input"


def test_send_message_rejects_invalid_types_and_oversized_values():
    assert json.loads(
        send_message.invoke({"to": 22, "text": "hello"})
    )["code"] == "invalid_input"

    assert json.loads(
        send_message.invoke({"to": "Ravi", "text": "x" * 2001})
    )["code"] == "invalid_input"


def test_database_lookup_finds_vendor():
    hits = json.loads(
        database_lookup.invoke({"dataset": "vendors", "record_id": "101"})
    )
    assert hits
    assert hits[0]["vendor_id"] == "101"


def test_database_lookup_finds_invoice():
    hits = json.loads(
        database_lookup.invoke({"dataset": "invoices", "record_id": "1001"})
    )
    assert hits
    assert hits[0]["invoice_id"] == "1001"


def test_database_lookup_invalid_dataset():
    assert database_lookup.invoke(
        {"dataset": "unknown", "record_id": "101"}
    ) == "[]"


def test_search_records_finds_vendor():
    hits = json.loads(
        search_records.invoke({"query": "Hyderabad", "dataset": "vendors"})
    )
    assert hits
    assert all(item["dataset"] == "vendors" for item in hits)


def test_search_records_empty_query():
    assert search_records.invoke({"query": "  "}) == "[]"


def test_search_records_all_datasets():
    hits = json.loads(
        search_records.invoke({"query": "INR", "dataset": "all"})
    )
    assert hits
    assert len(hits) <= 20


def test_search_records_finds_invoice_by_natural_language_question():
    hits = json.loads(
        search_records.invoke({
            "query": "What is the total amount for invoice 1001?"
        })
    )

    invoice = next(
        item["record"] for item in hits
        if item["dataset"] == "invoices"
    )
    assert invoice["invoice_id"] == "1001"
    assert invoice["total_amount"] == "58233.28"


def test_search_records_finds_vendor_and_payment_information():
    vendor_hits = json.loads(
        search_records.invoke({"query": "vendor 139"})
    )
    payment_hits = json.loads(
        search_records.invoke({
            "query": "What is the payment status for invoice 1001?"
        })
    )

    assert any(
        item["dataset"] == "vendors"
        and item["record"]["vendor_id"] == "139"
        for item in vendor_hits
    )

    assert any(
        item["dataset"] == "payments"
        and item["record"]["payment_id"] == "501"
        for item in payment_hits
    )


# Day 7 messaging tests

def test_prepare_vendor_message():
    result = json.loads(
        prepare_vendor_message.invoke({
            "vendor_name": "ABC Suppliers",
            "message": "Please confirm your invoice.",
            "channel": "email",
        })
    )
    assert result["status"] == "prepared"
    assert result["sent"] is False


def test_prepare_vendor_message_invalid_channel():
    result = json.loads(
        prepare_vendor_message.invoke({
            "vendor_name": "ABC Suppliers",
            "message": "Invoice reminder",
            "channel": "unknown",
        })
    )
    assert result["status"] == "error"


# Day 7 payment tests

def test_check_payment_status_invalid_id():
    assert check_payment_status.invoke(
        {"payment_id": "INVALID_PAYMENT_ID"}
    ) == "[]"


def test_prepare_payment_review():
    result = json.loads(
        prepare_payment_review.invoke({"invoice_id": "1001"})
    )
    assert result["status"] == "review_prepared"
    assert result["payment_executed"] is False


def test_payment_tools_reject_malformed_identifiers():
    for result in (
        check_payment_status.invoke({"payment_id": "bad id"}),
        check_payment_status.invoke({"payment_id": 501}),
        prepare_payment_review.invoke({"invoice_id": ""}),
        prepare_payment_review.invoke({"invoice_id": "x" * 101}),
    ):
        assert json.loads(result)["code"] == "invalid_input"


def test_payment_review_is_read_only_and_no_execution_tool_is_registered():
    from app.tools import TOOLS

    result = json.loads(
        prepare_payment_review.invoke({"invoice_id": "1001"})
    )
    assert result["payment_executed"] is False
    assert not any(
        "execute_payment" in tool.name for tool in TOOLS
    )


# Day 7 calendar tests

def test_get_invoice_reminders():
    result = json.loads(get_invoice_reminders.invoke({}))
    assert isinstance(result, list)


def test_prepare_invoice_reminder():
    result = json.loads(
        prepare_invoice_reminder.invoke({"invoice_id": "1001"})
    )
    assert result["status"] == "reminder_prepared"
    assert result["calendar_event_created"] is False


# Day 7 document tests

def test_find_invoice_document():
    result = json.loads(
        find_invoice_document.invoke({"invoice_id": "1001"})
    )
    assert result["status"] == "found"
    assert result["invoice_id"] == "1001"


def test_find_invoice_document_invalid_id():
    result = json.loads(
        find_invoice_document.invoke({"invoice_id": "INVALID_INVOICE"})
    )
    assert result["status"] == "not_found"


# Day 13 edge-case tests

def test_send_message_rejects_missing_arguments():
    for args in (
        {},
        {"to": "Ravi"},
        {"text": "Hello"},
    ):
        with pytest.raises(Exception):
            send_message.invoke(args)


def test_send_message_preserves_input_whitespace():
    result = send_message.invoke({
        "to": "  Ravi  ",
        "text": "  Hello vendor  ",
    })

    assert result == "(demo) message to   Ravi  :   Hello vendor  "


def test_database_lookup_handles_missing_record():
    result = database_lookup.invoke({
        "dataset": "vendors",
        "record_id": "999999",
    })
    assert result == "[]"


def test_search_records_rejects_invalid_dataset():
    result = search_records.invoke({
        "query": "Hyderabad",
        "dataset": "unknown",
    })
    assert result == "[]"


def test_search_records_handles_missing_query():
    with pytest.raises(Exception):
        search_records.invoke({})


def test_prepare_vendor_message_rejects_empty_fields():
    result = json.loads(
        prepare_vendor_message.invoke({
            "vendor_name": "",
            "message": "",
            "channel": "email",
        })
    )
    assert result["status"] == "error"


def test_prepare_invoice_reminder_rejects_invalid_id():
    result = json.loads(
        prepare_invoice_reminder.invoke({
            "invoice_id": "invalid id!",
        })
    )
    assert result["status"] == "error"


def test_find_invoice_document_handles_missing_document():
    result = json.loads(
        find_invoice_document.invoke({
            "invoice_id": "999999",
        })
    )
    assert result["status"] == "not_found"
