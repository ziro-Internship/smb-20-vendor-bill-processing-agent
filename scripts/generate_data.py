
"""
Day 4: Synthetic Vendor Bill Processing Dataset Generator

Usage:
    python scripts/generate_data.py
    python scripts/generate_data.py --seed 42

Generates five related CSV datasets in the data/ folder.
All records are synthetic and intended for testing only.
"""

import argparse
import random
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pandas as pd
from faker import Faker


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

CITIES = [
    "Hyderabad", "Bengaluru", "Chennai", "Pune", "Mumbai",
    "Delhi", "Vijayawada", "Visakhapatnam", "Kochi", "Jaipur"
]

ITEMS = [
    "Laptop and Computer Equipment",
    "Office Stationery",
    "Software Development Services",
    "Cloud Hosting Services",
    "IT Maintenance Services",
    "Transportation Services",
    "Office Furniture",
    "Networking Equipment",
    "Consulting Services",
    "Printing and Packaging"
]

PAYMENT_METHODS = ["UPI", "NEFT", "RTGS", "IMPS", "Cheque"]


def money(value):
    """Return a monetary value rounded to two decimal places."""
    return Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def make_gst_like_id():
    """Create a synthetic GSTIN-like identifier, not a valid registration."""
    return (
        random.choice(["27", "29", "36", "33", "07"])
        + "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=10))
        + "1Z"
        + random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    )


def generate_vendors(fake):
    vendors = []

    for vendor_id in range(101, 151):
        vendor_name = fake.company()
        city = random.choice(CITIES)

        vendors.append({
            "vendor_id": vendor_id,
            "vendor_name": vendor_name,
            "email": f"vendor{vendor_id}@example.com",
            "phone": fake.numerify("9#########"),
            "tax_id": make_gst_like_id(),
            "address": f"{fake.street_address()}, {city}, India",
            "created_at": fake.date_time_between(
                start_date="-2y", end_date="now"
            ).isoformat(sep=" ")
        })

    return vendors


def generate_invoices(fake, vendors):
    invoices = []
    line_items = []

    vendor_ids = [v["vendor_id"] for v in vendors]

    for index in range(200):
        invoice_id = 1001 + index
        vendor_id = random.choice(vendor_ids)

        # First ten invoices are original records.
        # Next ten intentionally repeat their vendor and invoice number.
        if 10 <= index < 20:
            original = invoices[index - 10]
            vendor_id = original["vendor_id"]
            invoice_number = original["invoice_number"]
            is_duplicate = True
        else:
            invoice_number = f"INV-2026-{index + 1:04d}"
            is_duplicate = False

        invoice_date = fake.date_between(
            start_date="-365d", end_date="today"
        )
        due_date = invoice_date + timedelta(days=random.randint(15, 45))

        subtotal = Decimal("0.00")
        tax_amount = Decimal("0.00")
        invoice_items = []

        # Exactly two line items per invoice: 200 x 2 = 400.
        for item_number in range(2):
            quantity = Decimal(str(random.randint(1, 10)))
            unit_price = money(random.randint(500, 25000))
            tax_rate = Decimal(str(random.choice([5, 12, 18])))

            base_amount = money(quantity * unit_price)
            item_tax = money(base_amount * tax_rate / Decimal("100"))
            line_total = money(base_amount + item_tax)

            subtotal += base_amount
            tax_amount += item_tax

            invoice_items.append({
                "item_id": len(line_items) + item_number + 1,
                "invoice_id": invoice_id,
                "item_description": random.choice(ITEMS),
                "quantity": str(quantity),
                "unit_price": str(unit_price),
                "tax_rate": str(tax_rate),
                "line_total": str(line_total)
            })

        subtotal = money(subtotal)
        tax_amount = money(tax_amount)
        total_amount = money(subtotal + tax_amount)

        # 70 paid, 50 approved with partial payment,
        # 20 approved without payment, 30 pending with zero payment,
        # 10 pending without payment, 20 rejected.
        if index < 70:
            invoice_status = "Paid"
        elif index < 140:
            invoice_status = "Approved"
        elif index < 180:
            invoice_status = "Pending"
        else:
            invoice_status = "Rejected"

        # Some invoice files are intentionally missing for validation tests.
        invoice_file = (
            "" if index in [25, 55, 95, 145]
            else f"synthetic_invoice_{invoice_id}.pdf"
        )

        invoices.append({
            "invoice_id": invoice_id,
            "vendor_id": vendor_id,
            "invoice_number": invoice_number,
            "invoice_date": invoice_date.isoformat(),
            "due_date": due_date.isoformat(),
            "subtotal": str(subtotal),
            "tax_amount": str(tax_amount),
            "total_amount": str(total_amount),
            "currency": "INR",
            "invoice_status": invoice_status,
            "invoice_file": invoice_file,
            "created_at": fake.date_time_between(
                start_date="-180d", end_date="now"
            ).isoformat(sep=" ")
        })

        line_items.extend(invoice_items)

    return invoices, line_items


def generate_payments(fake, invoices):
    payments = []

    # Exactly 150 payment rows:
    # 70 completed + 50 partial + 30 pending.
    payment_invoice_indices = list(range(150))

    for payment_index, invoice_index in enumerate(payment_invoice_indices):
        invoice = invoices[invoice_index]
        total = Decimal(invoice["total_amount"])

        if payment_index < 70:
            payment_status = "Completed"
            payment_amount = total
            payment_date = (
                fake.date_between(
                    start_date=date.fromisoformat(invoice["invoice_date"]),
                    end_date="today"
                ).isoformat()
            )
        elif payment_index < 120:
            payment_status = "Partial"
            payment_amount = money(
                total * Decimal(str(random.uniform(0.20, 0.80)))
            )
            payment_date = (
                fake.date_between(
                    start_date=date.fromisoformat(invoice["invoice_date"]),
                    end_date="today"
                ).isoformat()
            )
        else:
            payment_status = "Pending"
            payment_amount = Decimal("0.00")
            payment_date = ""

        payments.append({
            "payment_id": 501 + payment_index,
            "invoice_id": invoice["invoice_id"],
            "payment_date": payment_date,
            "payment_amount": str(payment_amount),
            "payment_method": random.choice(PAYMENT_METHODS),
            "payment_status": payment_status,
            "transaction_reference": (
                f"SYN-TXN-{payment_index + 1:06d}"
            )
        })

    return payments


def generate_processing_logs(fake, invoices):
    logs = []

    # One extraction log for each of 200 invoices.
    for index, invoice in enumerate(invoices):
        is_duplicate = 10 <= index < 20

        logs.append({
            "log_id": len(logs) + 1,
            "invoice_id": invoice["invoice_id"],
            "action_type": "Data Extraction",
            "action_status": "Success",
            "confidence_score": str(
                money(random.uniform(90, 99.99))
            ),
            "remarks": "Synthetic invoice fields extracted.",
            "processed_at": fake.date_time_between(
                start_date="-180d", end_date="now"
            ).isoformat(sep=" ")
        })

    # Add 100 more logs to reach exactly 300.
    for extra_index in range(100):
        invoice = invoices[extra_index]

        if 10 <= extra_index < 20:
            action_type = "Duplicate Check"
            action_status = "Success"
            remarks = (
                "Duplicate invoice number detected for this vendor. "
                "Flagged for manual review; not approved for payment."
            )
        else:
            action_type = "Invoice Validation"
            action_status = "Success"
            remarks = (
                "Validation completed. "
                "Review missing invoice file if applicable."
            )

        logs.append({
            "log_id": len(logs) + 1,
            "invoice_id": invoice["invoice_id"],
            "action_type": action_type,
            "action_status": action_status,
            "confidence_score": str(
                money(random.uniform(90, 99.99))
            ),
            "remarks": remarks,
            "processed_at": fake.date_time_between(
                start_date="-180d", end_date="now"
            ).isoformat(sep=" ")
        })

    return logs


def validate_datasets(vendors, invoices, line_items, payments, logs):
    """Check row counts, IDs, foreign keys and financial consistency."""

    assert len(vendors) == 50
    assert len(invoices) == 200
    assert len(line_items) == 400
    assert len(payments) == 150
    assert len(logs) == 300

    vendor_ids = {v["vendor_id"] for v in vendors}
    invoice_ids = {i["invoice_id"] for i in invoices}

    assert all(i["vendor_id"] in vendor_ids for i in invoices)
    assert all(x["invoice_id"] in invoice_ids for x in line_items)
    assert all(p["invoice_id"] in invoice_ids for p in payments)
    assert all(log["invoice_id"] in invoice_ids for log in logs)

    assert len({v["vendor_id"] for v in vendors}) == 50
    assert len({i["invoice_id"] for i in invoices}) == 200

    for invoice in invoices:
        assert money(invoice["total_amount"]) == (
            money(invoice["subtotal"]) + money(invoice["tax_amount"])
        )
        assert invoice["invoice_date"] <= invoice["due_date"]

    invoice_totals = {
        i["invoice_id"]: money(i["total_amount"]) for i in invoices
    }
    paid_totals = {}

    for payment in payments:
        invoice_id = payment["invoice_id"]
        paid_totals[invoice_id] = (
            paid_totals.get(invoice_id, Decimal("0.00"))
            + money(payment["payment_amount"])
        )

    for invoice_id, paid_amount in paid_totals.items():
        assert paid_amount <= invoice_totals[invoice_id]

    # Each invoice must have exactly two line items.
    item_counts = {}
    for item in line_items:
        item_counts[item["invoice_id"]] = (
            item_counts.get(item["invoice_id"], 0) + 1
        )
    assert all(count == 2 for count in item_counts.values())
    assert len(item_counts) == 200


def save_csv(filename, records):
    output_path = DATA_DIR / filename
    pd.DataFrame(records).to_csv(output_path, index=False)
    print(f"Created {filename}: {len(records)} rows")


def main():
    parser = argparse.ArgumentParser(
        description="Generate synthetic vendor bill processing datasets."
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    Faker.seed(args.seed)
    fake = Faker("en_IN")
    fake.seed_instance(args.seed)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    vendors = generate_vendors(fake)
    invoices, line_items = generate_invoices(fake, vendors)
    payments = generate_payments(fake, invoices)
    logs = generate_processing_logs(fake, invoices)

    validate_datasets(
        vendors, invoices, line_items, payments, logs
    )

    save_csv("vendors.csv", vendors)
    save_csv("invoices.csv", invoices)
    save_csv("invoice_line_items.csv", line_items)
    save_csv("payments.csv", payments)
    save_csv("processing_logs.csv", logs)

    print("\nAll validation checks passed.")
    print(f"Total records generated: "
          f"{len(vendors) + len(invoices) + len(line_items) + len(payments) + len(logs)}")
    print(f"Output directory: {DATA_DIR}")


if __name__ == "__main__":
    main()
