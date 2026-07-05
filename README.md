# AR Substantive Testing Assistant

A tool that runs a first-pass set of substantive analytical procedures over a
trade receivables (AR) listing and produces a working-paper-style output: each
flagged item mapped to its audit rationale, the applicable Thai standard
(TSA/TFRS, with international equivalents), and a suggested follow-up procedure.

> **Positioning:** This is a *preparation aid*, not a decision-maker. It surfaces
> **risk indicators requiring auditor judgment**, not audit conclusions. Every
> flag is a starting point for a human procedure, not a verdict.

## What it does

Upload a CSV of receivables, set the testing ("as of") date, and the tool:
- Computes aging buckets and days outstanding
- Flags: past-due 90+, customer concentration (>10% of AR), related-party
  balances, credit balances, unusually round amounts, possible duplicates, and
  data-integrity anomalies (e.g. invoices dated after period-end)
- For each flag, shows **why it matters**, the **standard** behind it, a
  **suggested procedure**, and a **confidence level**
- Exports the result as an Excel working paper

## Why AR

AR is one of the most confirmed, most sampled areas in a financial-statement
audit, and its analytical procedures (aging, recoverability, concentration) are
well established — which makes it a clean, defensible scope for a focused tool.
Depth on one area beats shallow coverage of many.

## Tech

Python · pandas · Streamlit (UI) · openpyxl (Excel export). Minimal by design.

## Run

```bash
pip install pandas streamlit openpyxl
streamlit run app.py
```
Upload a CSV with columns: `customer_id, customer_name, invoice_number,
invoice_date, due_date, invoice_amount, amount_outstanding, related_party`.
See `USER_MANUAL.md` for details and the input template.

## How it was built

Spec-first (`SPEC.md`), then implemented module-by-module with an AI-assisted
build process (Claude Code), with each stage committed separately and validated
against a test dataset with known expected results (`tests/`). Design tradeoffs
are documented in `DESIGN_DECISIONS.md`.

## Limitations (by design)

- Assumes clean, well-formed CSV input (no data-cleaning layer)
- AR only — not AP, inventory, or revenue
- Thresholds are defensible defaults, not universal truths — they are adjustable
- Flags are indicators, not conclusions; all require human follow-up

## Standards referenced

TFRS 9 (IFRS 9), TAS 24 (IAS 24), TSA 240/315/500/505/550 (ISA equivalents).
Verify current versions against the Federation of Accounting Professions (FAP/TFAC).

## Disclaimer

Educational portfolio project. Not audit software; not for reliance on any real
engagement. Uses only synthetic sample data.
