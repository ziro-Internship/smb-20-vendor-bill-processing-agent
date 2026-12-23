"""Read-only database lookup and search tools for vendor bill processing."""

import csv
import json
import re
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

DATASET_ALIASES = {
    "vendor": "vendors",
    "supplier": "vendors",
    "invoice": "invoices",
    "bill": "invoices",
    "payment": "payments",
    "paid": "payments",
    "transaction": "payments",
    "line_item": "line_items",
    "line_items": "line_items",
    "invoice_line_items": "line_items",
    "item": "line_items",
    "processing_log": "processing_logs",
    "log": "processing_logs",
}

DATASET_TERMS = {
    "vendors": {"vendor", "vendors", "supplier", "suppliers"},
    "invoices": {"invoice", "invoices", "bill", "bills"},
    "payments": {
        "payment", "payments", "paid", "transaction", "transactions",
    },
    "line_items": {"line", "item", "items"},
    "processing_logs": {"processing", "log", "logs"},
}

STOP_WORDS = {
    "a", "an", "and", "are", "about", "can", "could", "do", "does",
    "for", "from", "give", "i", "in", "is", "it", "me", "of", "on",
    "please", "show", "tell", "the", "this", "to", "was", "what",
    "when", "where", "which", "who", "with",
}

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def _canonical_dataset(dataset: str) -> str:
    normalized = dataset.strip().lower().replace("-", "_").replace(" ", "_")
    if normalized in DATASETS or normalized == "all":
        return normalized
    return DATASET_ALIASES.get(normalized, normalized)


def _query_terms(text: str) -> list[str]:
    return [
        token for token in TOKEN_PATTERN.findall(text.lower())
        if token not in STOP_WORDS
    ]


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
    dataset = _canonical_dataset(dataset)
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
    """Find relevant records in the structured CSV datasets.

    Search invoice, vendor, payment, line-item and processing-log records using
    natural-language terms, names, locations, dates, amounts or record IDs.
    Returns matching source records as JSON; it does not search PDF or DOCX
    document contents.
    """
    query = query.strip()

    if not query:
        return "[]"

    terms = set(_query_terms(query))
    if not terms:
        return "[]"

    selected_dataset = _canonical_dataset(dataset)
    if selected_dataset == "all":
        selected = DATASETS
    elif selected_dataset in DATASETS:
        selected = {selected_dataset: DATASETS[selected_dataset]}
    else:
        return "[]"

    phrase = " ".join(_query_terms(query))
    ranked_results = []

    for name, filename in selected.items():
        if not filename:
            continue

        for record in _load_records(name):
            value_text = " ".join(str(value) for value in record.values())
            value_terms = set(_query_terms(value_text))
            field_terms = set(_query_terms(" ".join(record.keys())))

            score = (
                3 * len(terms & value_terms)
                + 0.5 * len(terms & field_terms)
                + 3 * len(terms & DATASET_TERMS[name])
            )
            normalized_values = " ".join(_query_terms(value_text))
            if phrase and phrase in normalized_values:
                score += 5

            if score:
                ranked_results.append((score, {
                    "dataset": name,
                    "record": record,
                }))

    ranked_results.sort(key=lambda result: result[0], reverse=True)
    return json.dumps(
        [result for _, result in ranked_results[:20]],
        ensure_ascii=False,
    )