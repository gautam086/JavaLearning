"""ARMN page object = ARMN_SetAddressFields (ARMN02 address entry)."""
from __future__ import annotations

from framework import screens

# field_id -> data column name (the value to type)
_FIELD_TO_COLUMN = {
    660:  "HOUSENUMBER",
    740:  "HOUSENAME",
    820:  "ADDRESSLINE1",
    900:  "ADDRESSLINE2",
    980:  "ADDRESSLINE3",
    1060: "ADDRESSLINE4",
    1140: "CITY",
    1220: "STATEPROVINCE",
    1242: "COUNTY",
    1300: "POSTALCODE",
    1380: "COUNTRYCODE",
}


def navigate_arqn_to_armn(term) -> None:
    """Step 5a: on ARQN type ARMN, Enter (ARMN02 displayed)."""
    term.set_field_coord(screens.COMMAND_FIELD, "ARMN", "command")
    term.press_enter()


def set_address_fields(term, data: dict) -> None:
    """
    Step 5b: type each address field on ARMN02 (no Enter - the template leaves
    ARMN with the command field). Values come from the data row by column name.
    """
    for field_id, column in _FIELD_TO_COLUMN.items():
        coord = screens.ARMN_FIELDS[field_id]
        term.set_field_coord(coord, data.get(column, ""), f"ARMN {column}")
    # NOTE: confirm whether ARMN02 needs an Enter/submit to COMMIT the change so
    # the ASHI memo is generated. If it does, add term.press_enter() here.
