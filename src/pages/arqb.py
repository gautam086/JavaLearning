"""ARQB page object = ARQB navigation."""
from __future__ import annotations

from framework import screens


def navigate_arqb_to_arqn(term) -> None:
    """Step 4: ARQB01 -> ARQN02."""
    term.set_field_coord(screens.COMMAND_FIELD, "ARQN", "command")
    term.press_enter()
