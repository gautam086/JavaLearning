"""ARQN page object = ARQN navigation + ReadAddress_ARQN (read stored address)."""
from __future__ import annotations

from framework import screens

# field_id -> actual-value key (what we read back on ARQN02)
_READ_FIELD_TO_KEY = {
    660:  "HOUSENUMBER",
    740:  "HOUSENAME",
    820:  "ADDRESSLINE1",
    900:  "ADDRESSLINE2",
    980:  "ADDRESSLINE3",
    1060: "ADDRESSLINE4",
    1140: "CITY",
    1220: "STATE_PROVINCE",
    1242: "COUNTY",
    1300: "POSTALCODE",
    1380: "COUNTRYCODE",
}


def navigate_armn_to_arqn(term) -> None:
    """Step 6a: ARMN02 -> ARQN02 (verify page)."""
    term.set_field_coord(screens.COMMAND_FIELD, "ARQN", "command")
    term.press_enter()


def read_address(term) -> dict:
    """Step 6b: read the stored address back from ARQN02 -> {key: value}."""
    actuals = {}
    for field_id, key in _READ_FIELD_TO_KEY.items():
        coord = screens.ARQN_READ_FIELDS[field_id]
        actuals[key] = term.read_field_coord(coord, f"ARQN {key}")
    return actuals


def navigate_arqn_to_ashi(term) -> None:
    """Step 7: on ARQN type ASHI, Enter (ASHI00), Enter again (ASHI01)."""
    term.set_field_coord(screens.COMMAND_FIELD, "ASHI", "command")
    term.press_enter()   # ASHI00
    term.press_enter()   # ASHI01
