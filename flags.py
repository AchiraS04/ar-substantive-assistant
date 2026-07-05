"""Pure flag functions for the AR Substantive Testing Assistant.

Each function implements one flag from SPEC.md section 3. All take a pandas
DataFrame (invoice_date / due_date already parsed as datetimes) plus any
threshold parameters, and return the set of invoice_numbers that trigger the
flag. No I/O, no printing.
"""

import pandas as pd


def flag_data_anomaly(df: pd.DataFrame, as_of_date) -> set:
    """DATA_ANOMALY: invoice_date > as_of_date OR invoice_date > due_date."""
    mask = (df["invoice_date"] > as_of_date) | (df["invoice_date"] > df["due_date"])
    return set(df.loc[mask, "invoice_number"])


def flag_past_due(df: pd.DataFrame, as_of_date, past_due_days: int = 90) -> set:
    """PAST_DUE_90+: days_outstanding > past_due_days AND amount_outstanding > 0.

    days_outstanding = as_of_date - due_date (SPEC section 3).
    """
    days_outstanding = (as_of_date - df["due_date"]).dt.days
    mask = (days_outstanding > past_due_days) & (df["amount_outstanding"] > 0)
    return set(df.loc[mask, "invoice_number"])


def flag_concentration(df: pd.DataFrame, concentration_pct: float = 0.10) -> set:
    """CONCENTRATION: customer's total outstanding > concentration_pct of total AR.

    Total AR is the sum of amount_outstanding across the whole listing,
    negatives and zeros included. All invoices of a concentrated customer are
    flagged, regardless of their individual outstanding amounts.
    """
    total_ar = df["amount_outstanding"].sum()
    customer_totals = df.groupby("customer_id")["amount_outstanding"].sum()
    concentrated = customer_totals[customer_totals > concentration_pct * total_ar].index
    mask = df["customer_id"].isin(concentrated)
    return set(df.loc[mask, "invoice_number"])


def flag_related_party(df: pd.DataFrame) -> set:
    """RELATED_PARTY: related_party = yes. Rule skipped if column absent."""
    if "related_party" not in df.columns:
        return set()
    mask = df["related_party"].astype(str).str.strip().str.lower() == "yes"
    return set(df.loc[mask, "invoice_number"])


def flag_credit_balance(df: pd.DataFrame) -> set:
    """CREDIT_BALANCE: amount_outstanding < 0."""
    mask = df["amount_outstanding"] < 0
    return set(df.loc[mask, "invoice_number"])


def flag_round_dollar(df: pd.DataFrame, round_denom: int = 10000) -> set:
    """ROUND_DOLLAR: invoice_amount is an exact multiple of round_denom AND
    at/above the median invoice_amount of the listing (relative rule, D4).
    """
    median_amount = df["invoice_amount"].median()
    mask = (df["invoice_amount"] % round_denom == 0) & (df["invoice_amount"] >= median_amount)
    return set(df.loc[mask, "invoice_number"])


def flag_possible_duplicate(df: pd.DataFrame, dup_window_days: int = 3) -> set:
    """POSSIBLE_DUPLICATE_REVIEW: same customer + same invoice_amount +
    invoice_dates within dup_window_days + different invoice_number.
    Both sides of a matching pair are flagged.
    """
    flagged = set()
    for _, group in df.groupby(["customer_id", "invoice_amount"]):
        if len(group) < 2:
            continue
        rows = group[["invoice_number", "invoice_date"]].values
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                inv_i, date_i = rows[i]
                inv_j, date_j = rows[j]
                if inv_i != inv_j and abs((date_i - date_j).days) <= dup_window_days:
                    flagged.add(inv_i)
                    flagged.add(inv_j)
    return flagged
