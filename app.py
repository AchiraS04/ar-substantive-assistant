"""Streamlit UI for the AR Substantive Testing Assistant.

Upload an AR listing CSV, set the as-of date and thresholds, review the item
table and findings detail, and download the Excel working paper.
"""

import io
from datetime import date, datetime

import pandas as pd
import streamlit as st

import engine
import export

REQUIRED_COLUMNS = [
    "customer_id", "customer_name", "invoice_number", "invoice_date",
    "due_date", "invoice_amount", "amount_outstanding",
]

st.set_page_config(page_title="AR Substantive Testing Assistant", layout="wide")
st.title("AR Substantive Testing Assistant")
st.caption(
    "First-pass substantive analytical procedures over a trade receivables listing. "
    "Flags are **risk indicators requiring auditor judgment**, not audit conclusions."
)

with st.sidebar:
    st.header("Parameters")
    as_of_input = st.date_input("As-of date (testing date)", value=date.today())
    st.subheader("Thresholds")
    past_due_days = st.number_input("Past-due days", min_value=1, value=90)
    concentration_pct = st.number_input(
        "Concentration % of total AR", min_value=0.1, max_value=100.0, value=10.0
    )
    round_denom = st.number_input("Round-number denomination", min_value=1, value=10000)
    dup_window_days = st.number_input("Duplicate window (days)", min_value=0, value=3)

uploaded = st.file_uploader("Upload AR listing CSV", type="csv")
if uploaded is None:
    st.info(
        "Upload a CSV with columns: customer_id, customer_name, invoice_number, "
        "invoice_date, due_date, invoice_amount, amount_outstanding, related_party "
        "(optional). Dates in YYYY-MM-DD. See USER_MANUAL.md."
    )
    st.stop()

try:
    df = pd.read_csv(uploaded, parse_dates=["invoice_date", "due_date"])
except (ValueError, KeyError) as exc:
    st.error(f"Could not read the CSV: {exc}")
    st.stop()

missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
if missing:
    st.error(f"Missing required column(s): {', '.join(missing)}")
    st.stop()

as_of_date = datetime.combine(as_of_input, datetime.min.time())
flags_by_invoice = engine.analyze(
    df,
    as_of_date,
    past_due_days=int(past_due_days),
    concentration_pct=concentration_pct / 100.0,
    round_denom=int(round_denom),
    dup_window_days=int(dup_window_days),
)
items = engine.build_item_table(df, as_of_date, flags_by_invoice)
findings = engine.build_findings_table(df, flags_by_invoice)

# Data integrity first (design decision D6): if the listing itself looks
# unreliable, say so before anything else.
anomalies = sorted(
    inv for inv, codes in flags_by_invoice.items() if "DATA_ANOMALY" in codes
)
if anomalies:
    st.warning(
        f"**Data anomaly detected** in: {', '.join(anomalies)}. "
        "Invoice dates are inconsistent with the as-of date or due date — "
        "investigate the integrity of the listing before relying on other flags "
        "(TSA 500 / ISA 500)."
    )

flagged_count = sum(1 for codes in flags_by_invoice.values() if codes)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Invoices", len(df))
col2.metric("Flagged invoices", flagged_count)
col3.metric("Findings", len(findings))
col4.metric("Total AR outstanding", f"{df['amount_outstanding'].sum():,.0f}")

st.subheader("Item table")
st.caption("Every invoice with days outstanding, aging bucket, and flag codes.")
st.dataframe(
    items[[c for c in (
        "customer_id", "customer_name", "invoice_number", "invoice_date",
        "due_date", "invoice_amount", "amount_outstanding", "related_party",
        "days_outstanding", "aging_bucket", "flags",
    ) if c in items.columns]],
    use_container_width=True,
    hide_index=True,
)

st.subheader("Findings detail")
if findings.empty:
    st.success("No flags triggered.")
else:
    st.caption(
        "One row per flag per invoice. Confidence: High = objective condition, "
        "Medium = often innocent, Low = candidate for review only."
    )
    st.dataframe(findings, use_container_width=True, hide_index=True)

buffer = io.BytesIO()
export.write_working_paper(items, findings, buffer)
st.download_button(
    "Download Excel working paper",
    data=buffer.getvalue(),
    file_name=f"ar_working_paper_{as_of_input.isoformat()}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
