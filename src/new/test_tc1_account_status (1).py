"""
TC2_ACCOUNT_STATUS_CLOSE - close an account by updating Block Codes, migrated from UFT.

Screen flow: ARIQ -> ARQB -> ARMB -> ARQB -> ARIQ
Purpose: on ARIQ enter Org + Account and drill to ARQB; open ARMB via PF6; set
Block Code 1 and Block Code 2; return to ARQB and read them back; PASS when the
read-back values match what was written. Then reset ARIQ with ASD.

Driven the COEUFT way - global TestPack selects, this case's own local sheet
holds the data:  Call RunTC("TC2_Account Status_Close", "AcctClose")
"""
import os
from datetime import datetime

import pytest

from framework import WordEvidence
from framework.data import (get_testpack_orgs, process_all_local_rows,
                            write_result, account_of)
from pages import ariq, arqb, armb, nav

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "TC2_TestData.xlsx")
# Explicit mapping, like UFT:  Call RunTC("TC2_Account Status_Close", "AcctClose")
TESTCASE_ID = "TC2_Account Status_Close"   # filters the global TestPack (tcName)
DATA_SHEET = "AcctClose"                    # this case's local data sheet (localSheetName)

PACKS = get_testpack_orgs(DATA_FILE, TESTCASE_ID)


@pytest.mark.parametrize("pack", PACKS, ids=[p["ORG"] for p in PACKS])
def test_tc2_account_close(term, pack):
    org = pack["ORG"]
    rows = process_all_local_rows(DATA_FILE, DATA_SHEET, org, pack["DataSets"])
    assert rows, f"No local rows for ORG {org} / DataSets {pack['DataSets'] or 'ALL'}"

    accounts = [account_of(r) for r in rows if account_of(r)]
    # one evidence document per ORG (cwordTemplate per ORG)
    ev = WordEvidence(term, tc_id="TC2_AccountStatusClose",
                      description="Close account by updating Block Codes on ARMB and validating the read-back.",
                      expected="Block Code 1 and Block Code 2 read back equal to what was written.",
                      org=org, account=", ".join(accounts))

    org_col = next((c for c in ("Organisation", "Org", "ORG") if c in rows[0]), "ORG")
    failures = []

    for data in rows:
        account = account_of(data)
        dsid = data.get("DataSetID", "")
        bc1 = data.get("BlockCodeUpdate1", "").strip()
        bc2 = data.get("BlockCodeUpdate2", "").strip()
        assert account, f"Account blank for ORG {org} DataSetID {dsid}"

        # Wrap the TC steps so a runtime error fails only this row, then recovers
        # to ASMU - exactly like UFT (On Error Resume Next + NavigateToScreen("ASMU")).
        try:
            # Step 1 - reach ARIQ (UFT NavigateToScreen("ARIQ"): ASD reset, then ARIQ)
            ev.log_step_no_evidence("Go to ARIQ screen", "ARIQ screen should be displayed",
                                    "Navigation via NavigateToScreen")
            nav.navigate_to_screen(term, "ARIQ")

            # Step 2 - identify the account on ARIQ and drill to ARQB
            ev.log_step(f"Enter Organisation {org} and Account {account} on ARIQ, then navigate to ARQB",
                        "ARQB should display the account's current Block Codes")
            ariq.inquiry(term, org, account, ev=ev)
            ariq.navigate_ariq_to_arqb(term, ev=ev)

            # Step 3 - open ARMB maintenance via PF6
            ev.log_step("Navigate ARQB to ARMB via PF6",
                        "ARMB maintenance screen should be displayed")
            arqb.navigate_arqb_to_armb(term, ev=ev)

            # Step 4 - apply the closure block codes
            ev.log_step(f"Set Block Code 1 = {bc1} and Block Code 2 = {bc2}, press Enter",
                        "Block codes should be accepted and committed without error")
            armb.set_block_codes(term, bc1, bc2, ev=ev)

            # Step 5 - return to ARQB and read the values back
            ev.log_step("Return to ARQB and read the Block Code fields",
                        f"Block Code 1 should read {bc1} and Block Code 2 should read {bc2}")
            armb.navigate_armb_to_arqb(term, ev=ev)
            actual1, actual2 = arqb.read_block_codes(term, ev=ev)

            # Validate (still on ARQB)
            ok = (actual1.strip() == bc1) and (actual2.strip() == bc2)
            if not ok:
                ev.report_fail("Block Codes",
                               f"got {actual1}/{actual2} (expected {bc1}/{bc2})")
                failures.append((dsid, account, f"{actual1}/{actual2}", f"{bc1}/{bc2}"))
            else:
                actual1 = actual1.strip()
                actual2 = actual2.strip()

            # Step 6 - reset back to a clean ARIQ
            ev.log_step("Navigate ARQB back to ARIQ and reset using ASD",
                        "ARIQ should return to Page00, ready for the next Account")
            arqb.navigate_arqb_to_ariq(term, ev=ev)
            ariq.reset_with_asd(term, ev=ev)

        except Exception as exc:
            # UFT: CaptureFailureEvidence, then recover so the NEXT row starts clean
            actual1 = actual2 = "ERROR"
            ev.report_fail("Runtime Error", str(exc))
            failures.append((dsid, account, "ERROR", str(exc)))
            try:
                term.reset()                          # clear a locked keyboard
                nav.navigate_to_screen(term, "ASMU")  # recovery baseline
            except Exception:
                pass

        # write-back the captured block codes, keyed on ORG + DataSetID
        key = ({org_col: org, "DataSetID": dsid} if dsid
               else {org_col: org, "Account": account})
        write_result(DATA_FILE, DATA_SHEET, key, None,
                     {"ActualBlockCode1": actual1, "ActualBlockCode2": actual2,
                      "RunAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})

    path = ev.save()
    print(f"Evidence [{org}]: {path}")

    assert not failures, f"ORG {org}: {len(failures)} account(s) had block-code mismatch: {failures}"
