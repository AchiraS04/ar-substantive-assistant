# Functional Specification — AR Substantive Testing Assistant

**Author:** [Your name]
**Version:** 1.0
**Status:** Locked before implementation

> This spec was written and sanity-checked against a test dataset *before* any
> application code was written. Implementation was AI-assisted (Claude Code);
> the audit logic, thresholds, and standard mappings below are my own design.

## 1. Purpose

A tool that performs a first-pass set of substantive analytical procedures over
a trade receivables (accounts receivable) listing, producing a working-paper-style
output of flagged items, each mapped to the audit rationale, the applicable
Thai standard, and a suggested follow-up procedure.

**Scope boundary:** AR only. Not AP, inventory, or revenue. Depth over breadth.

**Explicit non-goal:** This tool does **not** reach audit conclusions. It produces
*risk indicators requiring auditor judgment and follow-up.* It is a preparation
aid, not a replacement for the auditor.

## 2. Input

Single CSV. Required columns:

| Column | Type | Notes |
|---|---|---|
| customer_id | text | groups invoices per customer |
| customer_name | text | display |
| invoice_number | text | unique per invoice |
| invoice_date | date (YYYY-MM-DD) | |
| due_date | date (YYYY-MM-DD) | payment terms already applied |
| invoice_amount | number | original value |
| amount_outstanding | number | 0 if paid; may be negative |
| related_party | yes/no | optional; rule skipped if absent |

**Parameter (not a column):** `as_of_date` — the balance-sheet / testing date.

**Assumption:** clean, well-formed CSV. Data cleaning is out of scope (stated,
not hidden — a real engagement would have a separate data-integrity step).

## 3. Flags

Each flag = trigger + rationale + standard + procedure + confidence.
Confidence reflects how likely the flag is a real issue vs. an innocent pattern.

| Flag | Trigger | Confidence | Standard (Thai / intl equiv.) |
|---|---|---|---|
| DATA_ANOMALY | invoice_date > as_of OR invoice_date > due_date | High | TSA 500 / ISA 500 |
| PAST_DUE_90+ | days_outstanding > 90 AND amount_outstanding > 0 | High | TFRS 9 / IFRS 9; TSA 315 |
| CONCENTRATION | customer's total outstanding > 10% of total AR | High | TSA 315; TFRS 9 |
| RELATED_PARTY | related_party = yes | High | TAS 24 / IAS 24; TSA 550 |
| CREDIT_BALANCE | amount_outstanding < 0 | Medium | TSA 500 |
| ROUND_DOLLAR | amount is exact multiple of 10,000 AND ≥ median invoice | Medium | TSA 240 / ISA 240 |
| POSSIBLE_DUPLICATE_REVIEW | same customer + same amount + dates within 3 days + different invoice_number | Low | TSA 240; TSA 500 |

`days_outstanding = as_of_date − due_date`.
Aging buckets: Current (not yet due), 1–30, 31–60, 61–90, 90+.

## 4. Output

1. **Full item table** — every invoice, aging bucket, days outstanding, flag codes.
2. **Findings detail** — per flagged invoice: each flag with confidence, rationale,
   standard, and suggested procedure (working-paper style).
3. **Excel export** — the above as a `.xlsx` so it resembles a real working paper.

## 5. Thresholds — and why they are parameters, not hard-coded constants

All thresholds are configurable, because in real audit they are set by engagement
judgment and materiality, not universal law:
- 90-day past-due window
- 10% concentration threshold
- 10,000 round-number denomination
- 3-day duplicate window

Defaults are defensible starting points, **not** claims of universal correctness.
See DESIGN_DECISIONS.md for the reasoning behind each default.

## 6. Validation approach

Correctness is verified against a hand-constructed test CSV containing planted
edge cases (a post-period "ghost" invoice, a genuine-looking duplicate pair, a
credit balance, a concentrated customer, clean controls). Each planted case has a
known expected result. See `tests/`.
