# DATA Schema – Vendor Bill Processing Agent

## 1. Overview

This document defines the synthetic data schema for the Vendor Bill Processing Agent.

The system is designed to process vendor invoices, extract invoice information, validate records, detect duplicate invoices, track payment status, and generate financial summaries.

All sample records in this document are synthetic and do not represent real businesses or individuals.

## 2. Database Design

The database consists of five main tables:

1. `vendors` – Stores vendor information.
2. `invoices` – Stores vendor invoice details.
3. `invoice_line_items` – Stores individual products or services listed on invoices.
4. `payments` – Stores invoice payment information.
5. `processing_logs` – Tracks invoice processing activities and validation results.

## 3. Table 1: Vendors

**Purpose:** Store information about vendors who submit invoices.

| Field | Data Type | Description |
|---|---|---|
| vendor_id | INTEGER | Primary key |
| vendor_name | VARCHAR(150) | Vendor business name |
| email | VARCHAR(150) | Vendor email |
| phone | VARCHAR(20) | Vendor contact number |
| tax_id | VARCHAR(50) | Synthetic tax identification number |
| address | TEXT | Vendor address |
| created_at | TIMESTAMP | Record creation date |

**Sample records:**

| vendor_id | vendor_name | email | tax_id |
|---|---|---|---|
| 101 | ABC Technologies | abc@example.com | TAX1001 |
| 102 | Global Office Supplies | global@example.com | TAX1002 |
| 103 | Prime Logistics | prime@example.com | TAX1003 |

## 4. Table 2: Invoices

**Purpose:** Store the main information extracted from vendor invoices.

| Field | Data Type | Description |
|---|---|---|
| invoice_id | INTEGER | Primary key |
| vendor_id | INTEGER | Foreign key referencing vendors |
| invoice_number | VARCHAR(100) | Vendor invoice number |
| invoice_date | DATE | Invoice issue date |
| due_date | DATE | Payment due date |
| subtotal | DECIMAL(12,2) | Amount before tax |
| tax_amount | DECIMAL(12,2) | Tax amount |
| total_amount | DECIMAL(12,2) | Final invoice amount |
| currency | VARCHAR(3) | Invoice currency |
| invoice_status | VARCHAR(30) | Processing status |
| invoice_file | VARCHAR(255) | Invoice document reference |
| created_at | TIMESTAMP | Record creation date |

**Sample records:**

| invoice_id | vendor_id | invoice_number | total_amount | invoice_status |
|---|---|---|---:|---|
| 1001 | 101 | INV-2026-001 | 11800.00 | Pending |
| 1002 | 102 | INV-2026-002 | 5900.00 | Approved |
| 1003 | 103 | INV-2026-003 | 23600.00 | Rejected |

## 5. Table 3: Invoice Line Items

**Purpose:** Store individual products or services mentioned in an invoice.

| Field | Data Type | Description |
|---|---|---|
| item_id | INTEGER | Primary key |
| invoice_id | INTEGER | Foreign key referencing invoices |
| item_description | VARCHAR(255) | Product or service description |
| quantity | DECIMAL(10,2) | Item quantity |
| unit_price | DECIMAL(12,2) | Price per unit |
| tax_rate | DECIMAL(5,2) | Tax percentage |
| line_total | DECIMAL(12,2) | Total line amount |

**Sample records:**

| item_id | invoice_id | item_description | quantity | unit_price | line_total |
|---|---|---|---:|---:|---:|
| 1 | 1001 | Computer Equipment | 2 | 5000.00 | 10000.00 |
| 2 | 1002 | Office Paper | 10 | 500.00 | 5000.00 |
| 3 | 1003 | Transport Services | 4 | 5000.00 | 20000.00 |

## 6. Table 4: Payments

**Purpose:** Track payments made against vendor invoices.

| Field | Data Type | Description |
|---|---|---|
| payment_id | INTEGER | Primary key |
| invoice_id | INTEGER | Foreign key referencing invoices |
| payment_date | DATE | Payment date |
| payment_amount | DECIMAL(12,2) | Amount paid |
| payment_method | VARCHAR(50) | Payment method |
| payment_status | VARCHAR(30) | Payment status |
| transaction_reference | VARCHAR(100) | Synthetic transaction reference |

**Sample records:**

| payment_id | invoice_id | payment_date | payment_amount | payment_status |
|---|---|---|---:|---|
| 501 | 1002 | 2026-12-15 | 5900.00 | Completed |
| 502 | 1001 | NULL | 0.00 | Pending |
| 503 | 1003 | NULL | 0.00 | Not Paid |

## 7. Table 5: Processing Logs

**Purpose:** Maintain a record of invoice processing, extraction, validation, and duplicate detection activities.

| Field | Data Type | Description |
|---|---|---|
| log_id | INTEGER | Primary key |
| invoice_id | INTEGER | Foreign key referencing invoices |
| action_type | VARCHAR(100) | Processing activity |
| action_status | VARCHAR(30) | Success or failure |
| confidence_score | DECIMAL(5,2) | Extraction confidence percentage |
| remarks | TEXT | Processing details |
| processed_at | TIMESTAMP | Processing date and time |

**Sample records:**

| log_id | invoice_id | action_type | action_status | confidence_score |
|---|---|---|---|---:|
| 1 | 1001 | Data Extraction | Success | 98.50 |
| 2 | 1002 | Invoice Validation | Success | 99.00 |
| 3 | 1003 | Duplicate Check | Success | 96.00 |

## 8. Table Relationships

The database follows a relational structure.

- One vendor can submit multiple invoices.
- One invoice belongs to one vendor.
- One invoice can contain multiple line items.
- One invoice can have multiple payment records.
- One invoice can have multiple processing logs.

**Relationship diagram:**

```text
       VENDORS
          |
          | 1 : Many
          |
       INVOICES
          |
    +-----+------+----------------+
    |            |                |
    |            |                |
    v            v                v
INVOICE_      PAYMENTS       PROCESSING_
LINE_ITEMS                    LOGS
```

## 9. Data Validation Rules

The following rules will be used to maintain data quality:

1. Every invoice must have a unique invoice ID.
2. Vendor IDs must reference existing vendors.
3. Invoice numbers should be unique for the same vendor.
4. Invoice dates cannot be later than the due date.
5. Invoice amounts must not be negative.
6. Total amount must equal subtotal plus tax amount.
7. Payment amounts must not exceed the invoice balance.
8. Invoice status must be one of Pending, Approved, Rejected, or Paid.
9. Duplicate invoices must be flagged before payment approval.
10. Required invoice fields must not be empty.

## 10. Synthetic Data Generation Plan

The initial synthetic dataset will contain:

| Dataset | Target Records |
|---|---:|
| Vendors | 50 |
| Invoices | 200 |
| Invoice Line Items | 400 |
| Payments | 150 |
| Processing Logs | 300 |

The generated data will include:

- Different vendor names and invoice numbers.
- Multiple invoice amounts and dates.
- Pending, approved, rejected, and paid invoices.
- Missing invoice fields for validation testing.
- Duplicate invoice scenarios.
- Different payment statuses.
- Different extraction confidence scores.

## 11. Data Quality and Testing

The synthetic dataset will be used to test:

- Invoice data extraction.
- Missing field identification.
- Incorrect amount validation.
- Duplicate invoice detection.
- Vendor information verification.
- Payment status tracking.
- Invoice processing performance.

## 12. Expected Outcome

This schema provides a structured foundation for the Vendor Bill Processing Agent.

It supports invoice extraction, validation, duplicate detection, payment tracking, and processing history.

The synthetic dataset will help test the agent's accuracy, reliability, and ability to automate repetitive invoice-processing activities.