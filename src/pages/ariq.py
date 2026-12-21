"""ARIQ page object = ARIQ_Functions.qfl (navigation + account inquiry)."""
from __future__ import annotations

from framework import screens


def navigate_to_ariq(term) -> None:
    """Step 1: reach the ARIQ screen from the main menu."""
    # TODO: type ARIQ in the command field and Enter (COMMAND_FIELD in screens.py)
    term.set_field_coord(screens.COMMAND_FIELD, "ARIQ", "command")
    term.press_enter()


def inquiry(term, org: str, account: str) -> str:
    """Step 2: enter Organization + Account, submit, return the Account Status."""
    term.set_field_coord(screens.ARIQ_ORG_FIELD, org, "ARIQ Org")
    term.set_field_coord(screens.ARIQ_ACCOUNT_FIELD, account, "ARIQ Account")
    term.press_enter()
    return term.read_field_coord(screens.ARIQ_STATUS_FIELD, "ARIQ Status")


def navigate_ariq_to_arqb(term) -> None:
    """Step 3: ARIQ -> ARQB01."""
    term.set_field_coord(screens.COMMAND_FIELD, "ARQB", "command")
    term.press_enter()


def reset_with_asd(term) -> None:
    """Step 11: type ASD in the command field to reset ARIQ to Page00."""
    term.set_field_coord(screens.ARIQ_COMMAND_FIELD, "ASD", "ARIQ command")
    term.press_enter()
