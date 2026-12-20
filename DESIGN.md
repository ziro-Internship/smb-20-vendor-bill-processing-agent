# Agent Design – Day 5
## SMB Vendor Bill Processing Agent

## 1. Graph Architecture

The agent uses **LangGraph** to process vendor bills through extraction, validation, duplicate detection, and human approval before performing sensitive actions.

```mermaid
flowchart TD
    A([START]) --> B[Receive Vendor Invoice]
    B --> C[Extract Invoice Details]
    C --> D[Validate Invoice Data]
    D --> E{Valid Invoice?}

    E -->|No| F[Flag Validation Errors]
    F --> Z([END])

    E -->|Yes| G[Check Duplicate Invoice]
    G --> H{Duplicate Found?}

    H -->|Yes| I[Flag for Manual Review]
    I --> Z

    H -->|No| J[Lookup Vendor Record]
    J --> K[Prepare Processing Summary]
    K --> L[Human Approval]

    L --> M{Approved?}
    M -->|No| N[Reject or Hold Invoice]
    N --> Z

    M -->|Yes| O[Execute Approved Action]
    O --> P[Update Processing Status]
    P --> Q[Save Audit Record]
    Q --> Z
```

### Graph workflow

1. Receive a vendor invoice.
2. Extract invoice number, vendor name, date, due date, and amount.
3. Validate required fields and invoice values.
4. Check whether the invoice already exists.
5. Look up the vendor record.
6. Prepare a processing summary.
7. Pause and request human approval for sensitive actions.
8. Execute only approved actions.
9. Save the processing result and audit information.

## 2. Agent State

The LangGraph state maintains information throughout the invoice-processing workflow.

| State Key | Description |
|---|---|
| messages | Conversation and agent execution history |
| invoice_id | Unique invoice identifier |
| vendor_name | Name of the vendor |
| invoice_number | Vendor invoice number |
| invoice_date | Date of invoice |
| due_date | Payment due date |
| invoice_amount | Total invoice amount in INR |
| validation_status | Valid or invalid invoice status |
| duplicate_status | Duplicate or unique invoice status |
| pending_action | Sensitive action waiting for approval |
| approved | Human approval decision |
| approval_status | Pending, approved, or rejected |
| payment_status | Current payment processing status |
| error_message | Validation or processing errors |

## 3. Tools

The agent uses tools to retrieve information, validate invoices, and perform approved operations.

| Tool | Purpose | Human Approval Required? |
|---|---|---|
| extract_invoice | Extract details from invoice documents | No |
| validate_invoice | Validate mandatory fields and amounts | No |
| lookup_record | Search vendor and invoice records | No |
| check_duplicate | Identify duplicate invoices | No |
| send_message | Send a message to a vendor | Yes |
| update_payment_status | Update payment processing status | Yes |

## 4. Human Approval Points

Human approval is required before performing actions that could affect vendors or financial records.

**Approval is required for:**

- Sending messages or payment-related communication to vendors.
- Updating payment status or triggering a payment-related action.
- Handling invoices flagged for manual review.

**Approval workflow:**

1. The agent prepares the proposed action and relevant invoice details.
2. LangGraph pauses execution at the human approval point.
3. A human reviews the information.
4. The human approves or rejects the action.
5. The graph resumes using the human's decision.
6. Rejected actions are not executed.

The approval mechanism is designed around a LangGraph human-in-the-loop workflow using an interrupt and a persistent checkpointer.

## 5. What the Agent Must Never Do

- Never invent invoice numbers, vendor details, prices, or payment information.
- Never process an invalid invoice as valid.
- Never ignore duplicate invoice warnings.
- Never send vendor messages without the required human approval.
- Never execute payment-related actions without authorization.
- Never expose confidential vendor or invoice information to unauthorized users.
- Never silently modify invoice or payment records.
- Never hide errors or approval decisions from the audit history.

## 6. Expected Outcome

The agent should reduce manual invoice-processing effort while maintaining accuracy, transparency, and human control over sensitive financial operations.

The workflow separates automated tasks from sensitive actions that require human authorization.