# User Manual — AR Substantive Testing Assistant

## 1. Install & launch
```bash
pip install pandas streamlit openpyxl
streamlit run app.py
```
A browser tab opens with the app.

## 2. Prepare your input CSV

Columns (header row required, exact names):

| Column | Required | Example | Notes |
|---|---|---|---|
| customer_id | yes | C001 | groups a customer's invoices |
| customer_name | yes | Siam Trading Co | |
| invoice_number | yes | INV-1001 | unique |
| invoice_date | yes | 2025-10-03 | YYYY-MM-DD |
| due_date | yes | 2025-11-02 | YYYY-MM-DD |
| invoice_amount | yes | 147382 | original value |
| amount_outstanding | yes | 147382 | 0 if paid; negative allowed |
| related_party | optional | no | yes/no; skipped if column absent |

Use only synthetic/sample data. Do not upload real client data to a portfolio tool.

## 3. Set parameters in the app

- **As-of date** — the date you are testing the balance as of (e.g. fiscal
  year-end). Aging and data-anomaly checks are relative to this date.
- **Thresholds** (optional; sensible defaults provided):
  - Past-due days (default 90)
  - Concentration % (default 10%)
  - Round-number denomination (default 10,000)
  - Duplicate window in days (default 3)

## 4. Read the output

**Item table** — every invoice with its aging bucket, days outstanding, and any
flag codes.

**Findings detail** — for each flagged invoice, each flag shows:
- **Confidence** — High / Medium / Low. Low means "candidate for review," not a
  finding. Use this to prioritise.
- **Why** — the audit rationale in plain language.
- **Standard** — the TSA/TFRS reference (with international equivalent).
- **Procedure** — the suggested next audit step.

**Excel export** — click download to get the working-paper `.xlsx`.

## 5. Flag reference

| Flag | Meaning | What to do |
|---|---|---|
| DATA_ANOMALY | Date inconsistency (e.g. invoice after period-end) | Investigate data integrity before relying on the listing |
| PAST_DUE_90+ | Outstanding >90 days | Check subsequent receipts; assess allowance |
| CONCENTRATION | Customer >10% of total AR | Confirm balance; assess customer credit standing |
| RELATED_PARTY | Related-party balance | Check disclosure and arm's-length terms |
| CREDIT_BALANCE | Negative receivable | Inspect credit memo; consider reclassification |
| ROUND_DOLLAR | Unusually round large amount | Trace to supporting documents |
| POSSIBLE_DUPLICATE_REVIEW | Possible duplicate billing | Trace both invoices to source documents |

## 6. Important limits
- Assumes clean input; it does not clean or validate messy data beyond the
  date-anomaly check.
- Flags are **indicators**, not conclusions. Every one needs human follow-up.
- Thresholds are adjustable defaults, not universal rules.
