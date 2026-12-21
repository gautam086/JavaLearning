"""
TC1_ACCOUNT_STATUS - the canonical Account Status inquiry, migrated from UFT.

Screen flow: ARIQ (inquiry only)
Purpose: enter Organisation + Account on ARIQ, submit, read the Account Status
field and validate it. This is the foundational TC - fewest moving parts, so the
best parity yardstick against the UFT P2_TC1 / AcctStatus.

Data-driven over ORG rows (= RunTC / ProcessAllLocalRows). If a row's
ExpectedStatus is filled, the status must equal it; if blank, the status must
just be non-blank (= the UFT non-blank check).
"""
import os
from datetime import datetime

import pytest

from framework import WordEvidence
from framework.data import load_rows, write_result
from pages import ariq

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "TC1_TestData.xlsx")
ROWS = load_rows(DATA_FILE, "TC1")


@pytest.mark.parametrize("data", ROWS, ids=[r.get("ORG", "?") for r in ROWS])
def test_tc1_account_status(term, data):
    org = data["ORG"]
    account = data["Account"]
    expected = data.get("ExpectedStatus", "").strip()
    ev = WordEvidence(term, tc_id="TC1_AccountStatus",
                      description="Inquire an account on ARIQ and validate the Account Status.",
                      expected="ARIQ returns the account and the Account Status is non-blank.",
                      org=org, account=account)

    # Guard: nothing to test without the key data (= the UFT blank-data check)
    assert account, f"Account is blank for ORG {org}"

    # Step 1 - go to ARIQ (navigation only, ARIQ shown in Step 2)
    ev.log_step_no_evidence("Go to ARIQ screen", "ARIQ screen should be displayed",
                            "N/A - Navigation only; ARIQ shown in Step 2")
    ariq.navigate_to_ariq(term)

    # Step 2 - inquiry: enter Org + Account, Enter, read Account Status
    # (captures 1_ARIQ00 fields entered, 2_ARIQ01 inquiry result)
    ev.log_step(
        f"Enter Organisation {org} and Account {account} on ARIQ, press Enter, "
        f"and read the Account Status field",
        "ARIQ inquiry submitted successfully and Account Status returns non-blank")
    status = ariq.inquiry(term, org, account, ev=ev)

    status_ok = (status.strip().upper() == expected.upper()) if expected else (status.strip() != "")
    if not status_ok:
        ev.report_fail("Account Status",
                       f"got '{status}' (expected {expected or 'non-blank'})")

    # Step 3 - reset ARIQ with ASD (captures 3_ARIQ01 ASD typed, 4_ARIQ00 Page00)
    ev.log_step("Reset ARIQ screen using ASD command",
                "ARIQ should return to Page00, ready for next Account")
    ariq.reset_with_asd(term, ev=ev)

    path = ev.save()
    print(f"Evidence: {path}")

    # write-back the CAPTURED value to the data sheet (= DataTable write-back).
    # Pass/Fail is NOT written - the pytest report / batch runner owns the verdict.
    write_result(DATA_FILE, "TC1", "ORG", org, {
        "ActualStatus": status,
        "RunAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })

    if expected:
        assert status.strip().upper() == expected.upper(), \
            f"ORG {org}: expected Account Status '{expected}', got '{status}'"
    else:
        assert status.strip() != "", f"ORG {org}: Account Status came back blank"
