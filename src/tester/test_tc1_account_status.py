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

import pytest

from framework import WordEvidence
from framework.data import load_rows
from pages import ariq

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "TC1_TestData.xlsx")
ROWS = load_rows(DATA_FILE, "TC1")


@pytest.mark.parametrize("data", ROWS, ids=[r.get("ORG", "?") for r in ROWS])
def test_tc1_account_status(term, data):
    org = data["ORG"]
    account = data["Account"]
    expected = data.get("ExpectedStatus", "").strip()
    ev = WordEvidence(term, f"TC1_ORG{org}")

    # Guard: nothing to test without the key data (= the UFT blank-data check)
    assert account, f"Account is blank for ORG {org}"

    # Step 1 - go to ARIQ
    ev.log_step_no_evidence("Go to ARIQ screen", "ARIQ screen should be displayed")
    ariq.navigate_to_ariq(term)

    # Step 2 - inquiry: enter Org + Account, submit, read Account Status
    ev.log_step(f"Enter Organisation {org} and Account {account} on ARIQ",
                "ARIQ inquiry submitted and Account Status displayed")
    status = ariq.inquiry(term, org, account)
    ev.capture_step("ARIQ01_AccountStatus", f"Account Status = {status}")

    # Step 3 - validate
    ev.log_step_no_evidence("Validate Account Status",
                            f"Account Status should be {'non-blank' if not expected else expected}")
    ok = (status.strip().upper() == expected.upper()) if expected else (status.strip() != "")
    if ok:
        ev.report_pass("Account Status", f"Status={status}" + (f" (expected {expected})" if expected else ""))
    else:
        ev.capture_failure_evidence("Account Status",
                                    expected or "<non-blank>", status)

    # reset ARIQ to Page00, ready for the next account
    ariq.reset_with_asd(term)

    path = ev.save()
    print(f"Evidence: {path}")
    if expected:
        assert status.strip().upper() == expected.upper(), \
            f"ORG {org}: expected Account Status '{expected}', got '{status}'"
    else:
        assert status.strip() != "", f"ORG {org}: Account Status came back blank"
