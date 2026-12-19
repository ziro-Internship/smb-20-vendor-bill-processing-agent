
from pathlib import Path
import pandas as pd

DATA = Path("data")

vendors = pd.read_csv(DATA / "vendors.csv")
invoices = pd.read_csv(DATA / "invoices.csv")
items = pd.read_csv(DATA / "invoice_line_items.csv")
payments = pd.read_csv(DATA / "payments.csv")
logs = pd.read_csv(DATA / "processing_logs.csv")

checks = {
    "Unique vendor IDs": vendors["vendor_id"].is_unique,
    "Unique invoice IDs": invoices["invoice_id"].is_unique,
    "All invoice vendors exist": invoices["vendor_id"].isin(
        vendors["vendor_id"]
    ).all(),
    "All line item invoices exist": items["invoice_id"].isin(
        invoices["invoice_id"]
    ).all(),
    "All payment invoices exist": payments["invoice_id"].isin(
        invoices["invoice_id"]
    ).all(),
    "All log invoices exist": logs["invoice_id"].isin(
        invoices["invoice_id"]
    ).all(),
    "Invoice totals are correct": (
        (invoices["subtotal"] + invoices["tax_amount"]).round(2)
        == invoices["total_amount"].round(2)
    ).all(),
    "Exactly two line items per invoice": (
        items.groupby("invoice_id").size().eq(2).all()
        and items["invoice_id"].nunique() == len(invoices)
    ),
    "Payment amounts do not exceed invoice totals": (
        payments.merge(
            invoices[["invoice_id", "total_amount"]],
            on="invoice_id"
        )["payment_amount"]
        <= payments.merge(
            invoices[["invoice_id", "total_amount"]],
            on="invoice_id"
        )["total_amount"]
    ).all()
}

print("\nDATA QUALITY VALIDATION")
print("-" * 40)

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {name}")

print("-" * 40)
print(f"Passed: {sum(checks.values())}/{len(checks)} checks")

print("\nDuplicate invoice numbers:")
print(
    invoices[invoices.duplicated(
        subset=["vendor_id", "invoice_number"],
        keep=False
    )][["vendor_id", "invoice_number"]]
)

print("\nMissing invoice files:", invoices["invoice_file"].isna().sum())

if not all(checks.values()):
    raise SystemExit("Data quality validation failed.")

print("\nAll data quality checks passed!")
