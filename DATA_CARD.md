# DATA CARD – Vendor Bill Processing Agent

## 1. Dataset Overview

**Project:** Vendor Bill Processing Agent  
**Internship:** Ziro.digital 20-Day AI Agent Internship  
**Dataset Type:** Synthetic / Artificially Generated Data  
**Domain:** Finance, Accounting, Vendor Invoice Processing  
**Generation Date:** 2026-12-19

**Purpose:** To develop and test an AI agent that automates vendor invoice extraction, validation, duplicate detection, and payment tracking.

All records are artificially generated and do not represent actual businesses, vendors, or financial transactions.

## 2. Dataset Description

The dataset represents a simulated Indian business environment.

It includes:
- Indian vendor and business names.
- Indian cities and business addresses.
- Synthetic GSTIN-like identifiers.
- Invoice numbers and invoice dates.
- Invoice amounts in Indian Rupees (INR).
- GST and tax information.
- Payment records and transaction references.
- Invoice processing and validation logs.

## 3. Dataset Files and Actual Generated Counts

| File | Description | Actual Rows |
|---|---|---:|
| vendors.csv | Vendor information and contact details | 50 |
| invoices.csv | Invoice details, amounts, dates, and status | 200 |
| invoice_line_items.csv | Products and services listed in invoices | 400 |
| payments.csv | Payment amounts, dates, and status | 150 |
| processing_logs.csv | Invoice processing and validation activities | 300 |
| **Total** | | **1,100** |

## 4. Data Generation Method

The dataset was generated using:

- **Python Faker:** Generates fictional names, addresses, emails, dates, and business information.
- **Python:** Creates structured records, relationships, invoice amounts, and CSV files.
- **Pandas:** Stores generated datasets as CSV files and supports validation.

Generation configuration:
- Random seed: 42
- Localization: Indian English (`en_IN`)
- Currency: INR
- Output format: CSV

The generation script is located at `scripts/generate_data.py`.

## 5. Actual Dataset Size

| Dataset | Target Records | Actual Records |
|---|---:|---:|
| Vendors | 50 | 50 |
| Invoices | 200 | 200 |
| Invoice Line Items | 400 | 400 |
| Payments | 150 | 150 |
| Processing Logs | 300 | 300 |
| **Total** | **1,100** | **1,100** |

All five datasets were successfully generated and saved in the `data/` directory.

## 6. Data Quality and Validation

The generated datasets were tested using `scripts/validate_data.py`.

The following validation checks passed:

1. Unique vendor IDs — PASS
2. Unique invoice IDs — PASS
3. All invoice vendors exist — PASS
4. All line item invoices exist — PASS
5. All payment invoices exist — PASS
6. All processing log invoices exist — PASS
7. Invoice totals are correct — PASS
8. Exactly two line items per invoice — PASS
9. Payment amounts do not exceed invoice totals — PASS

**Validation result: 9/9 checks passed.**

Additional test scenarios:
- 10 duplicate invoice-number cases were identified.
- 4 invoices have missing invoice file references.

Duplicate invoice cases are intentionally included to test duplicate detection.

## 7. Intended Use

This dataset is intended for:

- Testing invoice data extraction.
- Testing invoice validation workflows.
- Detecting duplicate vendor invoices.
- Testing payment status tracking.
- Evaluating invoice processing accuracy.
- Testing AI agent workflows with structured financial data.

## 8. Limitations

- All records are synthetic and not actual financial transactions.
- Generated names and addresses may coincidentally resemble real entities.
- Synthetic GSTIN-like values are for testing only and are not verified tax registrations.
- Invoice descriptions and financial values may not represent every real business scenario.
- Synthetic data cannot fully reproduce the complexity of real-world accounting systems.

## 9. Privacy and Security

No real customer, vendor, bank account, or confidential financial information is intentionally included.

Synthetic transaction references and contact information are used for testing purposes only.

## 10. Expected Outcome

The generated dataset provides a consistent foundation for developing and evaluating the Vendor Bill Processing Agent.

It supports testing invoice extraction, validation, duplicate detection, payment tracking, and processing summaries in a simulated Indian business environment.