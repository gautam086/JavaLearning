"""
TC1_ACCOUNT_STATUS - the canonical Account Status inquiry, migrated from UFT.

Screen flow: ARIQ (inquiry only)
Purpose: enter Organisation + Account on ARIQ, submit, read the Account Status
field and validate it. The foundational TC - fewest moving parts.

Driven the COEUFT way - global TestPack selects, this case's own local sheet
holds the data:
  - RunTC          -> parametrize over ORGs the TestPack flags Execute = Y
  - ProcessAllLocalRows -> the local-sheet rows for that ORG whose DataSetID
                           is in the selected DataSets list (ORG + DataSetID)
  - TC1_Execute    -> inquire + validate each matching account
  - cwordTemplate  -> ONE combined Word evidence document per ORG
If a row's ExpectedStatus is filled, the status must equal it; if blank, the
status must just be non-blank (= the UFT non-blank check).
"""
import os
from datetime import datetime

import pytest

from framework import WordEvidence
from framework.data import (get_testpack_orgs, process_all_local_rows,
                            write_result, account_of)
from pages import ariq

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "TC1_TestData.xlsx")
# Explicit mapping, like UFT:  Call RunTC("TC1_AccountStatus", "ReadARQBScreen")
TESTCASE_ID = "TC1_AccountStatus"      # filters the global TestPack (tcName)
DATA_SHEET = "ReadARQBScreen"          # this case's local data sheet (localSheetName)

# RunTC: one parametrized case per ORG the master marks Execute = Y for this TC.
PACKS = get_testpack_orgs(DATA_FILE, TESTCASE_ID)


@pytest.mark.parametrize("pack", PACKS, ids=[p["ORG"] for p in PACKS])
def test_tc1_account_status(term, pack):
    org = pack["ORG"]
    # ProcessAllLocalRows: accounts in this case's local sheet for ORG + DataSets.
    rows = process_all_local_rows(DATA_FILE, DATA_SHEET, org, pack["DataSets"])
    assert rows, f"No local rows for ORG {org} / DataSets {pack['DataSets'] or 'ALL'}"

    accounts = [account_of(r) for r in rows if account_of(r)]
    # SetupEnvironment: one evidence document per ORG (cwordTemplate per ORG).
    ev = WordEvidence(term, tc_id="TC1_AccountStatus",
                      description="Inquire each selected account on ARIQ and validate the Account Status.",
                      expected="ARIQ returns each account and its Account Status matches / is non-blank.",
                      org=org, account=", ".join(accounts))

    # Navigate once per ORG
    ev.log_step_no_evidence("Go to ARIQ screen", "ARIQ screen should be displayed",
                            "N/A - Navigation only; inquiries shown per account below")
    ariq.navigate_to_ariq(term)

    # which column carries ORG in this local sheet (Organisation / Org / ORG)
    org_col = next((c for c in ("Organisation", "Org", "ORG") if c in rows[0]), "ORG")

    failures = []
    for data in rows:             # SetupRow per account (evidence counters NOT reset)
        account = account_of(data)
        dsid = data.get("DataSetID", "")
        expected = data.get("ExpectedStatus", "").strip()
        assert account, f"Account blank for ORG {org} DataSetID {dsid}"

        # TC1_Execute: inquiry + validate this account (captures ARIQ00 / ARIQ01)
        ev.log_step(
            f"[{dsid}] Enter Organisation {org} and Account {account} on ARIQ, "
            f"press Enter, and read the Account Status field",
            "ARIQ inquiry submitted and Account Status is correct / non-blank")
        status = ariq.inquiry(term, org, account, ev=ev)

        ok = (status.strip().upper() == expected.upper()) if expected else (status.strip() != "")
        if not ok:
            ev.report_fail(f"Account Status [{dsid}]",
                           f"got '{status}' (expected {expected or 'non-blank'})")
            failures.append((dsid, account, status, expected or "non-blank"))

        # Reset ARIQ with ASD before the next account (captures ASD / Page00)
        ev.log_step("Reset ARIQ screen using ASD command",
                    "ARIQ should return to Page00, ready for next Account")
        ariq.reset_with_asd(term, ev=ev)

        # write-back the captured value, keyed uniquely on TC + ORG + DataSetID.
        # Pass/Fail is NOT written - the pytest report / batch runner owns it.
        key = ({org_col: org, "DataSetID": dsid} if dsid
               else {org_col: org, "Account": account})   # Phase 1 has no DataSetID
        write_result(DATA_FILE, DATA_SHEET, key, None,
                     {"ActualStatus": status,
                      "RunAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})

    path = ev.save()              # one combined Word doc for this ORG
    print(f"Evidence [{org}]: {path}")

    assert not failures, (
        f"ORG {org}: {len(failures)} account(s) failed Account Status: {failures}")
