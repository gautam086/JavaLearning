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


# --------------------------------------------------------------------------
# TestPack = the COEUFT execution driver. Two sheets, two different matches:
#
#   Global TestPack sheet : Testcase_ID | ORG | Execute | ... | DataSets
#       (only A/B/C/H are read; Result + time columns are ignored)
#       Matched on Testcase_ID + ORG + Execute = Y -> gives the selected DataSets.
#
#   Local data sheet      : ORG | DataSetID | ...fields...   (one PER test case)
#       The TEST CASE NAME picks which local sheet to load, so rows inside are
#       matched on ORG + DataSetID ONLY - never on Testcase_ID.
#
# Selection chain:  Testcase_ID -> ORG -> DataSetID -> matching local rows.
# Phase 1: DataSetID is optional (blank DataSets = all rows for the ORG).
# Phase 2 (P2_ sheets): DataSetID is mandatory. Per ORG; one evidence doc per ORG.
#
# Mirrors the UFT helpers:
#   get_testpack_orgs      -> GetTestPackORGs      (ORGs with Execute = Y)
#   get_testpack_datasets  -> GetTestPackDataSets  (the selected DataSetIDs, CSV)
#   in_csv_list / any_in_csv_list -> InCsvList / AnyInCsvList
#   process_all_local_rows -> ProcessAllLocalRows  (local rows for ORG + DataSetID)
# --------------------------------------------------------------------------
_YES = {"Y", "YES", "1", "TRUE", "X"}


def _is_yes(v) -> bool:
    return str(v).strip().upper() in _YES if v is not None else False


def _csv(v) -> list[str]:
    return [x.strip() for x in str(v or "").replace(";", ",").split(",") if x.strip()]


def _tcid(row: dict) -> str:
    """The Testcase_ID value, tolerating header spelling variants."""
    return str(row.get("Testcase_ID") or row.get("TestCaseID")
               or row.get("TestcaseID") or "").strip()


def is_phase2(local_sheet_name: str) -> bool:
    """
    Phase 2 when the local sheet name begins with 'P2_' (the UFT convention).
    Phase 2 sheets require a DataSetID on every row; Phase 1 sheets don't.
    The Testcase_ID -> local sheet mapping is EXPLICIT: the test passes both,
    like UFT's RunTC(Testcase_ID, LocalSheetName). The sheet name is never
    derived from the Testcase_ID.
    """
    return str(local_sheet_name).upper().startswith("P2_")


def _org_local(row: dict) -> str:
    """
    Local-sheet ORG value: 'Organisation' (Phase 1), falling back to 'Org'
    (Phase 2 sheets) then 'ORG'. Mirrors the UFT DataTable fallback.
    """
    return str(row.get("Organisation") or row.get("Org")
               or row.get("ORG") or "").strip()


def account_of(row: dict) -> str:
    """Local-sheet account: 'Account', falling back to 'PrimaryAccount'."""
    return str(row.get("Account") or row.get("PrimaryAccount") or "").strip()


def in_csv_list(value, csv_list: list[str]) -> bool:
    """
    InCsvList(value, csv): True if value equals one of the list items,
    case-insensitive and trimmed. A blank value is never a member.
    """
    v = str(value).strip().upper()
    return v != "" and any(v == str(x).strip().upper() for x in csv_list)


def any_in_csv_list(values, csv_list: list[str]) -> bool:
    """
    AnyInCsvList(values, csv): True if ANY comma-separated item of `values`
    is in csv_list. A local row's DataSetID may itself hold several IDs
    (e.g. 'TD001,TD033'), and the row matches if any one of them was selected.
    """
    return any(in_csv_list(item, csv_list) for item in _csv(values))


def get_testpack_datasets(pack_row: dict) -> list[str]:
    """GetTestPackDataSets: the selected DataSetIDs (CSV) for a TC + ORG."""
    return _csv(pack_row.get("DataSets") or pack_row.get("DataSetID"))


def get_testpack_orgs(xlsx_path: str, testcase_id: str,
                      pack_sheet: str = "TestPack") -> list[dict]:
    """
    GetTestPackORGs: the master rows for this Testcase_ID flagged Execute = Y.
    testcase_id is the full test case NAME (e.g. "TC1_AccountStatus"). Each
    returned row carries a normalised 'ORG' and 'DataSets' (list) for the run.
    """
    out = []
    for p in load_rows(xlsx_path, pack_sheet):
        if _tcid(p) != str(testcase_id):
            continue
        if not _is_yes(p.get("Execute") or p.get("EXECUTE")):
            continue
        p["ORG"] = (p.get("ORG") or p.get("Org") or "").strip()
        p["DataSets"] = get_testpack_datasets(p)
        out.append(p)
    return out


def process_all_local_rows(xlsx_path: str, data_sheet: str,
                           org: str, selected: list[str]) -> list[dict]:
    """
    ProcessAllLocalRows: rows in this test case's own local sheet, matched on
    ORG + DataSetID. The sheet is already test-case-specific (the test case name
    chose it), so rows are NOT matched on Testcase_ID.

    - selected non-empty -> keep rows whose DataSetID intersects it
      (AnyInCsvList; a row's DataSetID may list several IDs).
    - selected empty + Phase 1 sheet -> all rows for the ORG run.
    - selected empty + Phase 2 (P2_) sheet -> error: DataSetIDs are mandatory.
    """
    if not selected and is_phase2(data_sheet):
        raise ValueError(
            f"Phase 2 sheet '{data_sheet}' requires DataSetIDs in the TestPack "
            f"(DataSets column) for ORG {org}; none were selected.")
    rows = load_rows(xlsx_path, data_sheet)
    rows = [r for r in rows if _org_local(r) == str(org)]
    if selected:
        rows = [r for r in rows if any_in_csv_list(r.get("DataSetID", ""), selected)]
    return rows


def write_result(xlsx_path: str, sheet: str, match, match_val=None,
                 updates: dict = None) -> bool:
    """
    Write-back = the DataTable write-back. Finds the matching row and writes each
    updates[col]=value into it, creating any missing column. Returns True if a
    row was written. Close the file in Excel first, or the save fails.

    'match' is either a single column name (+ match_val), or a dict of
    {column: value} that must ALL match (use this on the shared sheet, where a
    DataSetID is unique only within a TestCaseID + ORG).
    """
    criteria = match if isinstance(match, dict) else {match: match_val}

    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb[sheet]
    headers = [str(c.value).strip() if c.value is not None else ""
               for c in next(ws.iter_rows(min_row=1, max_row=1))]

    # ensure every update column exists (append new ones to the header row)
    for col in updates:
        if col not in headers:
            headers.append(col)
            ws.cell(row=1, column=len(headers), value=col)

    written = False
    for r in range(2, ws.max_row + 1):
        if all(str(ws.cell(row=r, column=headers.index(c) + 1).value).strip() == str(v)
               for c, v in criteria.items()):
            for col, val in updates.items():
                ws.cell(row=r, column=headers.index(col) + 1, value=val)
            written = True
            break

    wb.save(xlsx_path)
    return written
