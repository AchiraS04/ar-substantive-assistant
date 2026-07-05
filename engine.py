"""Engine for the AR Substantive Testing Assistant.

Loads the AR listing, runs all flags from flags.py, and builds the item and
findings tables described in SPEC.md section 4. All thresholds are parameters
with the SPEC defaults.
"""

import pandas as pd

import flags
from references import REFERENCES

# Canonical flag order: data integrity first (design decision D6), then by
# confidence tier as listed in SPEC.md section 3.
FLAG_ORDER = [
    "DATA_ANOMALY",
    "PAST_DUE_90+",
    "CONCENTRATION",
    "RELATED_PARTY",
    "CREDIT_BALANCE",
    "ROUND_DOLLAR",
    "POSSIBLE_DUPLICATE_REVIEW",
]


def load_csv(path) -> pd.DataFrame:
    """Load an AR listing CSV with invoice_date and due_date parsed as datetimes."""
    return pd.read_csv(path, parse_dates=["invoice_date", "due_date"])


def analyze(
    df: pd.DataFrame,
    as_of_date,
    past_due_days: int = 90,
    concentration_pct: float = 0.10,
    round_denom: int = 10000,
    dup_window_days: int = 3,
) -> dict:
    """Run every flag and return invoice_number -> set of flag codes.

    Every invoice in the listing appears in the result; clean invoices map to
    an empty set.
    """
    flagged = {
        "DATA_ANOMALY": flags.flag_data_anomaly(df, as_of_date),
        "PAST_DUE_90+": flags.flag_past_due(df, as_of_date, past_due_days),
        "CONCENTRATION": flags.flag_concentration(df, concentration_pct),
        "RELATED_PARTY": flags.flag_related_party(df),
        "CREDIT_BALANCE": flags.flag_credit_balance(df),
        "ROUND_DOLLAR": flags.flag_round_dollar(df, round_denom),
        "POSSIBLE_DUPLICATE_REVIEW": flags.flag_possible_duplicate(df, dup_window_days),
    }
    result = {inv: set() for inv in df["invoice_number"]}
    for code, invoices in flagged.items():
        for inv in invoices:
            result[inv].add(code)
    return result


def aging_bucket(days_outstanding: int) -> str:
    """Aging buckets per SPEC.md: Current (not yet due), 1-30, 31-60, 61-90, 90+."""
    if days_outstanding <= 0:
        return "Current"
    if days_outstanding <= 30:
        return "1-30"
    if days_outstanding <= 60:
        return "31-60"
    if days_outstanding <= 90:
        return "61-90"
    return "90+"


def build_item_table(df: pd.DataFrame, as_of_date, flags_by_invoice: dict) -> pd.DataFrame:
    """Full item table: every invoice with days outstanding, aging bucket, flag codes."""
    items = df.copy()
    items["days_outstanding"] = (as_of_date - items["due_date"]).dt.days
    items["aging_bucket"] = items["days_outstanding"].apply(aging_bucket)
    items["flags"] = items["invoice_number"].map(
        lambda inv: ", ".join(
            c for c in FLAG_ORDER if c in flags_by_invoice.get(inv, set())
        )
    )
    return items


def build_findings_table(df: pd.DataFrame, flags_by_invoice: dict) -> pd.DataFrame:
    """Findings detail: one row per (flagged invoice, flag) with confidence,
    rationale, standard, and suggested procedure (working-paper style).
    """
    rows = []
    for _, inv_row in df.iterrows():
        inv = inv_row["invoice_number"]
        for code in FLAG_ORDER:
            if code not in flags_by_invoice.get(inv, set()):
                continue
            ref = REFERENCES[code]
            rows.append({
                "invoice_number": inv,
                "customer_id": inv_row["customer_id"],
                "customer_name": inv_row["customer_name"],
                "amount_outstanding": inv_row["amount_outstanding"],
                "flag": code,
                "confidence": ref["confidence"],
                "rationale": ref["rationale"],
                "standard": ref["standard"],
                "procedure": ref["procedure"],
            })
    return pd.DataFrame(rows, columns=[
        "invoice_number", "customer_id", "customer_name", "amount_outstanding",
        "flag", "confidence", "rationale", "standard", "procedure",
    ])
