"""
Data layer = the DataTable equivalent.

Reads the same style of Excel test-data sheet the UFT framework uses (one row
per ORG), so you keep driving tests from Excel. Returns each row as a dict of
column -> trimmed string.
"""
from __future__ import annotations

import openpyxl


def load_rows(xlsx_path: str, sheet: str) -> list[dict]:
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h is not None else "" for h in rows[0]]
    out = []
    for r in rows[1:]:
        if all(c is None or str(c).strip() == "" for c in r):
            continue
        rec = {}
        for h, v in zip(headers, r):
            if h:
                rec[h] = "" if v is None else str(v).strip()
        out.append(rec)
    return out


def rows_for_org(xlsx_path: str, sheet: str, org: str) -> list[dict]:
    return [r for r in load_rows(xlsx_path, sheet) if r.get("ORG", "") == str(org)]


def write_result(xlsx_path: str, sheet: str, match_col: str, match_val,
                 updates: dict) -> bool:
    """
    Write-back = the DataTable write-back. Finds the row where match_col == match_val
    and writes each updates[col]=value into it, creating the column if missing.
    Returns True if a row was written. Close the file in Excel first, or the save fails.
    """
    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb[sheet]
    headers = [str(c.value).strip() if c.value is not None else ""
               for c in next(ws.iter_rows(min_row=1, max_row=1))]

    # ensure every update column exists (append new ones to the header row)
    for col in updates:
        if col not in headers:
            headers.append(col)
            ws.cell(row=1, column=len(headers), value=col)

    m = headers.index(match_col)
    written = False
    for r in range(2, ws.max_row + 1):
        if str(ws.cell(row=r, column=m + 1).value).strip() == str(match_val):
            for col, val in updates.items():
                ws.cell(row=r, column=headers.index(col) + 1, value=val)
            written = True
            break

    wb.save(xlsx_path)
    return written
