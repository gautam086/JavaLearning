"""
Fixtures: one logged-on terminal per session (= RunTC / TC0_EnsureLogon).

Set VISIBLE=1 to watch wc3270 while developing; leave unset for headless CI.
"""
import os

import pytest

from framework import Settings, Terminal, ensure_session

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


@pytest.fixture(scope="session")
def cfg() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def term(cfg):
    # default to a visible emulator so you can see / do the one-time manual signon
    visible = os.environ.get("VISIBLE", "1").strip() in ("1", "true", "True")
    # emulator_args carries -codepage / -accepthostname (= the Robot EMU_ARGS)
    t = Terminal(visible=visible, timeout=30, evidence_dir="evidence",
                 extra_args=cfg.emulator_args)
    ensure_session(t, cfg)   # NO signon - assumes the session is already up
    yield t
    t.close()
