import json

from app.tools.example_tool import lookup_record, send_message
from app.tools.database_tool import database_lookup, search_records


def test_lookup_finds_by_city():
    hits = json.loads(lookup_record.invoke({"query": "Hyderabad"}))
    assert hits, "expected at least one record in Hyderabad"
    assert all(h["city"] == "Hyderabad" for h in hits)
    assert len(hits) <= 5


def test_lookup_empty_query_returns_nothing():
    assert lookup_record.invoke({"query": "  "}) == "[]"


def test_send_message_is_demo_only():
    assert "(demo)" in send_message.invoke({"to": "Ravi", "text": "hello"})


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
    hits = json.loads(search_records.invoke({"query": "INR", "dataset": "all"}))
    assert hits
    assert len(hits) <= 20