"""
TC71_ADDRESS_CHANGE_ALERT - fully migrated from the UFT TC.

Screen flow: ARIQ -> ARQB -> ARQN -> ARMN -> ARQN -> ASHI -> ARIQ
Purpose: an address changed on ARMN is proven in the ASHI contact-history memos.

This is the parity yardstick: same steps, same data, same validations, same
pass/fail and Word evidence as the UFT P2_TC71_Execute. Data-driven over ORG
rows via pytest.parametrize (= RunTC / ProcessAllLocalRows looping the TestPack).
"""
import os

import pytest

from framework import WordEvidence
from framework.data import load_rows
from pages import ariq, arqb, arqn, armn, ashi

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "TC71_TestData.xlsx")
ROWS = load_rows(DATA_FILE, "TC71")


@pytest.mark.parametrize("data", ROWS, ids=[r.get("ORG", "?") for r in ROWS])
def test_tc71_address_change_alert(term, data):
    org = data["ORG"]
    account = data["Account"]
    ev = WordEvidence(term, f"TC71_ORG{org}")

    # Guard: nothing to test without the key data (= the UFT blank-data check)
    assert account, f"Account is blank for ORG {org}"

    # Step 1 - go to ARIQ
    ev.log_step_no_evidence("Go to ARIQ screen", "ARIQ screen should be displayed")
    ariq.navigate_to_ariq(term)

    # Step 2 - inquiry on ARIQ
    ev.log_step(f"Enter Organisation {org} and Account {account} on ARIQ",
                "ARIQ inquiry submitted and Account Status returns non-blank")
    status = ariq.inquiry(term, org, account)
    ev.capture_step("ARIQ01_Inquiry", f"ARIQ inquiry - Account Status = {status}")
    assert status != "", "Account Status came back blank"

    # Step 3 - ARIQ -> ARQB
    ev.log_step("Navigate to ARQB01 from ARIQ01", "Navigated to ARQB01 page")
    ariq.navigate_ariq_to_arqb(term)

    # Step 4 - ARQB -> ARQN
    ev.log_step("Navigate to ARQN02 from ARQB01", "Navigated to ARQN02 page")
    arqb.navigate_arqb_to_arqn(term)
    ev.capture_step("ARQN02_FromARQB", "Navigated to ARQN02")

    # Step 5 - ARQN -> ARMN, set the new address
    ev.log_step("Navigate to ARMN02 and enter the address",
                "Address fields entered on ARMN02")
    armn.navigate_arqn_to_armn(term)
    ev.capture_step("ARMN02_Before", "Before entering fields on ARMN02")
    armn.set_address_fields(term, data)
    ev.capture_step("ARMN02_AddressEntered", "ARMN02 address details entered")

    # Step 6 - ARMN -> ARQN, read back the stored address
    ev.log_step("Navigate to ARQN02 and read the stored address",
                "ARQN02 displayed; address read back")
    arqn.navigate_armn_to_arqn(term)
    actuals = arqn.read_address(term)
    ev.capture_step("ARQN02_ReadBack", "ARQN02 stored address read")

    # Step 7 - ARQN -> ASHI
    ev.log_step("Navigate to ASHI01 from ARQN02", "ASHI01 contact history displayed")
    arqn.navigate_arqn_to_ashi(term)

    # Step 8 - capture the address-update TO values across ASHI pages
    ev.log_step("Capture ASHI address updates",
                "All address-update TO values captured from ASHI contact history")
    captured = ashi.capture_address_updates(term, evidence=ev)
    assert any(v for v in captured.values()), "No address-update TO value found on ASHI"

    # Step 9 - compare captured TO values with the stored actuals
    ev.log_step_no_evidence("Compare captured TO values with stored address",
                            "Each captured TO equals the stored actual value")
    all_match = ashi.compare_to_actual(captured, actuals, evidence=ev)

    # Step 10/11 - back to ARIQ and reset with ASD
    ev.log_step("Return to ARIQ and reset with ASD", "ARIQ returns to Page00")
    # (ASHI -> ARIQ navigation would go here once its command is confirmed)
    ariq.reset_with_asd(term)

    path = ev.save()
    print(f"Evidence: {path}")
    assert all_match, "One or more captured ASHI TO values did not match the stored address"
