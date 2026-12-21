"""
Session attach - NO signon (kept out for now, like TC0 is separate in UFT).

The test assumes the session is already authenticated and sitting on a screen -
exactly how your UFT TCs assume you're already logged in. This file does not
handle user / password / TOTP at all.

One honest caveat: py3270 spawns its own emulator and makes a fresh tn3270
connection, so a brand-new connect to a real region will land on the signon
screen (it does NOT share your open Reflection session). Two ways to "start on
a screen" without putting signon in code:

  * MANUAL_SIGNON=1 : run with a VISIBLE emulator (VISIBLE=1) and `pytest -s`;
    the fixture connects, then PAUSES so you sign in by hand once; press Enter
    and the automated steps take over on whatever screen you left it on.
  * Point it at a region/session that already lands on a usable screen.

START_SCREEN_MARKER (optional env) - text that must be visible to confirm you're
on the expected start screen (e.g. "CREDIT CARDS", "ASMU", "ARIQ").
"""
from __future__ import annotations

import os

from .config import Settings
from .terminal import Terminal


def ensure_session(term: Terminal, cfg: Settings) -> None:
    term.connect(cfg.connect_host)   # e.g. L:host:992 (TLS), like the Robot POC

    marker = os.environ.get("START_SCREEN_MARKER", "").strip()
    if marker and not term.screen_contains(marker):
        if os.environ.get("MANUAL_SIGNON", "").strip() in ("1", "true", "True"):
            # dev convenience: pause for a one-time manual signon (needs `pytest -s`)
            input(f"\n[ACTION] Sign in / navigate the emulator to a screen showing "
                  f"'{marker}', then press Enter here to continue...")
        else:
            raise RuntimeError(
                f"Expected to start on a screen showing '{marker}', but it isn't there. "
                f"The session must be already signed in. Either sign in manually first, "
                f"or set MANUAL_SIGNON=1 (with VISIBLE=1 and `pytest -s`) to pause for it."
            )
    # No marker set -> assume the session is already on a usable screen and proceed.
