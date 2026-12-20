"""Read-only database lookup and search tools for vendor bill processing."""

import csv
import json
from pathlib import Path

from langchain_core.tools import tool

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

DATASETS = {
    "vendors": "vendors.csv",
    "invoices": "invoices.csv",
    "payments": "payments.csv",
    "line_items": "invoice_line_items.csv",
    "processing_logs": "processing_logs.csv",
}


def _load_records(dataset: str) -> list[dict]:
    """Load records from an approved CSV dataset."""
    filename = DATASETS.get(dataset.lower())

    if not filename:
        return []

    file_path = DATA_DIR / filename

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


@tool
def database_lookup(dataset: str, record_id: str) -> str:
    """Find a vendor, invoice, payment, line item or processing log by its ID."""
    dataset = dataset.strip().lower()
    record_id = record_id.strip()

    if not record_id or dataset not in DATASETS:
        return "[]"

    id_columns = {
        "vendors": "vendor_id",
        "invoices": "invoice_id",
        "payments": "payment_id",
        "line_items": "item_id",
        "processing_logs": "log_id",
    }

    column = id_columns[dataset]

    records = _load_records(dataset)

    matches = [
        record for record in records
        if record.get(column, "").strip() == record_id
    ]

    return json.dumps(matches[:5], ensure_ascii=False)


@tool
def search_records(query: str, dataset: str = "all") -> str:
    """Search records by text across all datasets or one selected dataset."""
    query = query.strip().lower()

    if not query:
        return "[]"

    selected = (
        DATASETS
        if dataset.strip().lower() == "all"
        else {dataset.strip().lower(): DATASETS.get(dataset.strip().lower())}
    )

    results = []

    for name, filename in selected.items():
        if not filename:
            continue

        for record in _load_records(name):
            searchable_text = " ".join(str(value) for value in record.values())

            if query in searchable_text.lower():
                results.append({
                    "dataset": name,
                    "record": record,
                })

            if len(results) >= 20:
                return json.dumps(results, ensure_ascii=False)

    return json.dumps(results, ensure_ascii=False)