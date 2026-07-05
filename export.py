"""Excel working-paper export for the AR Substantive Testing Assistant.

Writes the full item table and the findings detail (SPEC.md section 4) to a
formatted .xlsx via openpyxl: bold header row, frozen panes, sized columns,
wrapped text for the narrative columns.
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF")
THIN_BORDER = Border(bottom=Side(style="thin", color="D9D9D9"))

ITEM_COLUMNS = {
    "customer_id": ("Customer ID", 12),
    "customer_name": ("Customer Name", 24),
    "invoice_number": ("Invoice No.", 14),
    "invoice_date": ("Invoice Date", 13),
    "due_date": ("Due Date", 13),
    "invoice_amount": ("Invoice Amount", 15),
    "amount_outstanding": ("Outstanding", 15),
    "related_party": ("Related Party", 13),
    "days_outstanding": ("Days Outstanding", 16),
    "aging_bucket": ("Aging Bucket", 13),
    "flags": ("Flags", 40),
}

FINDING_COLUMNS = {
    "invoice_number": ("Invoice No.", 14),
    "customer_id": ("Customer ID", 12),
    "customer_name": ("Customer Name", 24),
    "amount_outstanding": ("Outstanding", 15),
    "flag": ("Flag", 26),
    "confidence": ("Confidence", 11),
    "rationale": ("Rationale", 50),
    "standard": ("Standard", 24),
    "procedure": ("Suggested Procedure", 45),
}

AMOUNT_COLUMNS = {"invoice_amount", "amount_outstanding"}
DATE_COLUMNS = {"invoice_date", "due_date"}
WRAP_COLUMNS = {"flags", "rationale", "procedure", "standard"}


def _write_sheet(ws, df: pd.DataFrame, columns: dict) -> None:
    present = [c for c in columns if c in df.columns]
    for col_idx, col in enumerate(present, start=1):
        title, width = columns[col]
        cell = ws.cell(row=1, column=col_idx, value=title)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(vertical="center")
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    for row_idx, (_, row) in enumerate(df.iterrows(), start=2):
        for col_idx, col in enumerate(present, start=1):
            value = row[col]
            if col in DATE_COLUMNS and pd.notna(value):
                value = pd.Timestamp(value).strftime("%Y-%m-%d")
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = THIN_BORDER
            if col in AMOUNT_COLUMNS:
                cell.number_format = "#,##0"
            if col in WRAP_COLUMNS:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
            else:
                cell.alignment = Alignment(vertical="top")

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(present))}{max(len(df) + 1, 2)}"


def write_working_paper(items: pd.DataFrame, findings: pd.DataFrame, target) -> None:
    """Write the working paper to `target` (a file path or file-like object).

    Sheet 1 "AR Items" = full item table; sheet 2 "Findings" = per-flag detail
    with confidence, rationale, standard, and suggested procedure.
    """
    wb = Workbook()
    ws_items = wb.active
    ws_items.title = "AR Items"
    _write_sheet(ws_items, items, ITEM_COLUMNS)

    ws_findings = wb.create_sheet("Findings")
    _write_sheet(ws_findings, findings, FINDING_COLUMNS)

    wb.save(target)
