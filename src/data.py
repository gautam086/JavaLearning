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
