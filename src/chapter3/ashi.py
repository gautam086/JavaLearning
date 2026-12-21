"""
ASHI page object = ASHI_CaptureAddressUpdates + ASHI_CompareAddressToActual.

Direct Python port of the corrected VBScript: page forward with PF6 reading each
OWNER ADDRESS memo (Z305), take the field label from the OWNER ADDRESS header
line and the value from the TO line, keep the latest (newest/first-seen) per
field, ignore non-address memos (Z306 SMS, BILLING CYCLE), screenshot each page.
"""
from __future__ import annotations

# capture key  <-  screen label (de-spaced, uppercased)
_KEYS = ["ADDRESSLINE1", "ADDRESSLINE2", "ADDRESSLINE3", "ADDRESSLINE4",
         "CITY", "STATE_PROVINCE", "COUNTY", "POSTALCODE", "COUNTRYCODE"]
_LABELS = ["ADDRESS1", "ADDRESS2", "ADDRESS3", "ADDRESS4",
           "CITY", "STATE", "COUNTYCODE", "POSTALCODE", "COUNTRYCODE"]

# compare uses these keys (no HOUSE NUMBER/NAME - ASHI has no such labels)
_COMPARE_KEYS = list(_KEYS)


def capture_address_updates(term, evidence=None, max_pages: int = 25) -> dict:
    """Page ASHI with PF6, return {key: latest TO value} for address memos."""
    captured = {k: "" for k in _KEYS}
    cur_key = ""
    prev_text = ""

    for page_no in range(1, max_pages + 1):
        if evidence:
            evidence.capture_step(f"ASHI_AddrUpdate_P{page_no}",
                                  f"ASHI address updates - page {page_no}")
        rows = term.screen_rows()
        cur_text = "\n".join(rows)
        if page_no > 1 and cur_text == prev_text:
            break  # last page reached (PF6 no longer advances)
        prev_text = cur_text

        for line in rows:
            up = line.upper()
            trim = up.strip()

            # new memo header -> reset the current field key
            if "Z305" in up or "Z306" in up:
                cur_key = ""

            # OWNER ADDRESS header line -> field label is to its right
            oa = up.find("OWNER ADDRESS")
            if oa >= 0:
                label_raw = up[oa + len("OWNER ADDRESS"):]
                label_part = label_raw.replace(" ", "").replace(":", "")
                cur_key = ""
                for key, label in zip(_KEYS, _LABELS):
                    if label in label_part:
                        cur_key = key
                        break

            # TO line -> value after the colon; keep the first (newest) seen
            if cur_key and trim[:2] == "TO" and (trim[2:3] in (" ", ":")):
                colon = line.find(":")
                if colon >= 0:
                    if captured[cur_key] == "":
                        captured[cur_key] = line[colon + 1:].strip()
                    cur_key = ""

        term.press_pf(6)

    return captured


def compare_to_actual(captured: dict, actuals: dict, evidence=None) -> bool:
    """
    Compare each captured ASHI TO value with the matching actual read on ARQN
    (trim + uppercase both sides); skip a field whose actual is blank.
    Returns True only if all compared fields match.
    """
    all_match = True
    for key in _COMPARE_KEYS:
        actual_txt = str(actuals.get(key, "")).strip().upper()
        if actual_txt == "":
            continue
        expected_txt = str(captured.get(key, "")).strip().upper()
        if expected_txt == actual_txt:
            if evidence:
                evidence.report_pass(f"ASHI address {key}",
                                     f"Captured TO={expected_txt} | Actual={actual_txt}")
        else:
            all_match = False
            if evidence:
                evidence.capture_failure_evidence(f"ASHI address {key}",
                                                  expected_txt, actual_txt)
    return all_match
