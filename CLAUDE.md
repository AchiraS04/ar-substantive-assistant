# Project: AR Substantive Testing Assistant

Read SPEC.md first — it is the source of truth for all logic.

Conventions:
- Python 3, pandas. Keep dependencies to: pandas, openpyxl, streamlit.
- Modular structure: separate the flag logic (pure functions) from the UI.
  - flags.py        -> one pure function per flag, no I/O, easy to test
  - engine.py       -> loads CSV, runs all flags, builds the findings table
  - references.py   -> the flag -> (rationale, standard, procedure, confidence) map
  - export.py       -> writes the Excel working paper
  - app.py          -> Streamlit UI (upload CSV, set as_of_date + thresholds, show results, download Excel)
- All thresholds are function parameters with defaults, never magic numbers inline.
- Write tests in tests/ that run flags against tests/sample_ar.csv with known expected results.
- Do not invent audit logic beyond SPEC.md. If something is ambiguous, ask me.