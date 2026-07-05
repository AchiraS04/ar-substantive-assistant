"""
Known-answer tests for the AR Substantive Testing Assistant.

WHAT THIS PROVES (say this in interviews):
  I built a dataset with planted edge cases whose correct flags I worked out by
  hand, then asserted the tool reproduces exactly those results. This is how I
  validated the logic instead of eyeballing output.

CONTRACT REQUIRED FROM YOUR CODE:
  engine.py must expose:
      analyze(df, as_of_date, past_due_days=90, concentration_pct=0.10,
              round_denom=10000, dup_window_days=3) -> dict[str, set[str]]
      (invoice_number -> set of flag codes; empty set for a clean invoice)
  engine.py must also expose load_csv(path) -> DataFrame with invoice_date and
  due_date parsed as datetimes.

RUN IT:
  Plain (no extra tools):   python3 tests/test_flags.py
  With pytest if installed:  pytest tests/test_flags.py
"""
import os
import sys
from datetime import datetime

# Allow importing engine.py from the project root when run from anywhere.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import engine  # noqa: E402

CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_ar.csv")
AS_OF = datetime(2026, 6, 30)

# --- Expected results, derived by hand from sample_ar.csv (see comments) -------
# Total AR = 1,784,776  ->  10% concentration threshold = 178,477.60
#   Concentrated customers: C001 (351,297), C004 (500,000), C006 (310,288),
#                           C010 (250,000).  C007 dup pair = 167,840 -> NOT concentrated.
# Median invoice amount = 83,920  ->  ROUND_DOLLAR needs multiple of 10,000 AND >= median
#   500,000 (INV-1005) and 250,000 (INV-1012) qualify.
#   20,000 (INV-1014) is a multiple of 10,000 but BELOW median -> must NOT flag.
#   This is the control that proves the round-dollar rule is relative (design D4).
EXPECTED = {
    "INV-1001": {"PAST_DUE_90+", "CONCENTRATION"},               # 240 days past due, C001 concentrated
    "INV-1002": {"PAST_DUE_90+", "CONCENTRATION"},               # 205 days past due, C001 concentrated
    "INV-1003": {"PAST_DUE_90+"},                                # 255 days past due, not concentrated
    "INV-1004": set(),                                           # 27 days, clean control
    "INV-1005": {"PAST_DUE_90+", "ROUND_DOLLAR", "CONCENTRATION"},  # 353 days, 500k round, C004
    "INV-1006": set(),                                           # 11 days, clean control
    "INV-1007": {"RELATED_PARTY", "CONCENTRATION"},              # related party, C006 concentrated
    "INV-1008": {"POSSIBLE_DUPLICATE_REVIEW"},                   # pairs with INV-1009
    "INV-1009": {"POSSIBLE_DUPLICATE_REVIEW"},                   # pairs with INV-1008
    "INV-1010": {"CREDIT_BALANCE"},                              # outstanding = -5,000
    "INV-1011": set(),                                           # outstanding = 0, clean control
    "INV-1012": {"DATA_ANOMALY", "ROUND_DOLLAR", "CONCENTRATION"},  # dated after period-end, 250k round, C010
    "INV-1013": set(),                                           # future-dated invoice but within bounds, clean
    "INV-1014": set(),                                           # 20,000: round but below median -> NOT flagged (D4 control)
}


def _run():
    df = engine.load_csv(CSV)
    return engine.analyze(df, AS_OF)


def test_every_invoice_has_exact_expected_flags():
    result = _run()
    for inv, expected in EXPECTED.items():
        assert inv in result, f"{inv} missing from engine output"
        assert result[inv] == expected, (
            f"{inv}: expected {sorted(expected) or '[]'}, got {sorted(result[inv]) or '[]'}"
        )


def test_clean_controls_have_no_flags():
    result = _run()
    for inv in ("INV-1004", "INV-1006", "INV-1011", "INV-1013"):
        assert result[inv] == set(), f"{inv} should be clean, got {sorted(result[inv])}"


def test_ghost_invoice_is_the_most_flagged():
    # The fabricated post-period invoice should light up 3 independent flags.
    result = _run()
    assert result["INV-1012"] == {"DATA_ANOMALY", "ROUND_DOLLAR", "CONCENTRATION"}


def test_duplicate_pair_flags_both_sides():
    result = _run()
    assert "POSSIBLE_DUPLICATE_REVIEW" in result["INV-1008"]
    assert "POSSIBLE_DUPLICATE_REVIEW" in result["INV-1009"]


def test_round_dollar_is_relative_not_blanket():
    # Design D4: an amount flags only if it is a multiple of the denomination
    # AND at/above the median. INV-1014 (20,000) is an exact multiple of 10,000
    # but sits below the median, so a correct RELATIVE rule must NOT flag it.
    # A naive blanket "any multiple of 10,000" rule WOULD flag it -> this test
    # is what catches that regression.
    result = _run()
    assert "ROUND_DOLLAR" not in result["INV-1014"]   # multiple of 10k but below median
    assert "ROUND_DOLLAR" not in result["INV-1003"]   # 48,267 - not a multiple
    assert "ROUND_DOLLAR" in result["INV-1005"]       # 500,000 - multiple AND above median
    assert "ROUND_DOLLAR" in result["INV-1012"]       # 250,000 - multiple AND above median


# --- Plain-python runner so no pytest dependency is required -------------------
if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"FAIL  {t.__name__}: {e}")
        except Exception as e:  # noqa: BLE001
            print(f"ERROR {t.__name__}: {type(e).__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")
    sys.exit(0 if passed == len(tests) else 1)
