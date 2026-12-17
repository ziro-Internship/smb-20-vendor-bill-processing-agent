# Vendor Bill Processing Agent

## Agent ID: [Enter Your Assigned Agent ID]

## Agent Name: Vendor Bill Processing Agent

> An AI-powered agent that helps small and medium-sized businesses automate vendor invoice processing, extract bill information, validate invoice details, detect duplicates, and track payment status.

Built as part of the **Ziro.digital 20-Day Agent Internship**.

---

## Who uses it

The Vendor Bill Processing Agent is designed for small and medium-sized businesses (SMBs).

**Target users:**
- Accounts Payable Executives
- Accountants
- Finance Managers
- Business Owners

These users often handle vendor invoices manually using PDFs, emails, Excel spreadsheets, and accounting software. They have basic to intermediate technical knowledge.

For more details, see [PROBLEM.md](PROBLEM.md).

---

## What it does

The agent aims to provide the following capabilities:

1. **Invoice Data Extraction:** Extract vendor names, invoice numbers, invoice dates, due dates, and invoice amounts from vendor bills.
2. **Invoice Validation:** Verify important invoice fields and identify missing or incorrect information.
3. **Duplicate Detection:** Identify duplicate invoices to help prevent repeated payments.
4. **Invoice Status Tracking:** Track pending, approved, and rejected invoices.
5. **Invoice Summaries:** Generate summaries to help finance teams monitor bills and expenses.

---

## How it works

The intended workflow:

```text
START
  |
  v
Receive Vendor Invoice
  |
  v
Extract Invoice Information
  |
  v
Validate Invoice Details
  |
  v
Check for Duplicate Invoices
  |
  v
Human Approval (if required)
  |
  v
Update Invoice Records
  |
  v
Generate Processing Summary
  |
  v
END
```

The agent uses a structured workflow to process invoice information and support human review before important financial actions.

---

## Project Structure

```text
smb-20-vendor-bill-processing-agent/
|
|-- .github/
|-- app/
|-- config/
|-- data/
|-- evals/
|-- scripts/
|-- tests/
|
|-- .env.example
|-- .gitignore
|-- ADOPTION.md
|-- DATA_CARD.md
|-- DATA_SCHEMA.md
|-- DESIGN.md
|-- EVALS.md
|-- PROBLEM.md
|-- README.md
|-- requirements.txt
|-- Dockerfile
|-- docker