"""ARIQ page object = ARIQ_Functions.qfl (navigation + account inquiry)."""
from __future__ import annotations

from framework import screens


def navigate_to_ariq(term) -> None:
    """
    Step 1: confirm we're on the ARIQ Account Inquiry screen.

    Manual signon already leaves you on ARIQ, and typing the screen's own code
    in the command field is rejected by the host as a BOGUS TRANS-ID - so this
    step only verifies, it does not navigate.
    """
    if not term.screen_contains("ACCOUNT INQUIRY"):
        raise AssertionError(
            "Not on the ARIQ screen - get to the Account Inquiry screen first "
            "(the manual-signon pause is where you do that)."
        )


def inquiry(term, org: str, account: str, ev=None) -> str:
    """
    Step 2: enter Organization + Account, submit, return the Account Status.
    Captures 1_ARIQ00 (fields entered, Page00) and 2_ARIQ01 (inquiry result, Page01).
    """
    term.set_field_coord(screens.ARIQ_ORG_FIELD, org, "ARIQ Org")
    term.set_field_coord(screens.ARIQ_ACCOUNT_FIELD, account, "ARIQ Account")
    if ev:
        ev.capture_step("ARIQ00", f"Entered Organisation {org} and Account {account}")
    term.press_enter()
    if ev:
        ev.capture_step("ARIQ01", "Submitted ARIQ inquiry, screen advanced to ARIQ Page01")
    return term.read_field_coord(screens.ARIQ_STATUS_FIELD, "ARIQ Status")


def navigate_ariq_to_arqb(term) -> None:
    """Step 3: ARIQ -> ARQB01."""
    term.set_field_coord(screens.COMMAND_FIELD, "ARQB", "command")
    term.press_enter()


def reset_with_asd(term, ev=None) -> None:
    """
    Step 3: type ASD in the command field to reset ARIQ to Page00.
    Captures 3_ARIQ01 (ASD typed) and 4_ARIQ00 (back at blank Page00).
    """
    term.set_field_coord(screens.ARIQ_COMMAND_FIELD, "ASD", "ARIQ command")
    if ev:
        ev.capture_step("ARIQ01", "Set field to ASD to reset ARIQ screen")
    term.press_enter()
    if ev:
        ev.capture_step("ARIQ00", "Submitted reset and navigated back to ARIQ Page00")
