"""
py3270 wrapper = the Python form of your UFT TE object model.

  UFT  .TeField("field id:=X").CoETESet "Y"   ->  term.set_field(row, col, "Y")
  UFT  read a TeField                         ->  term.read_field(row, col, len)
  UFT  .SendKey TE_ENTER                      ->  term.press_enter()
  UFT  .SendKey TE_PF6                        ->  term.press_pf(6)
  UFT  TeScreen label check                   ->  term.screen_contains(text)

Screen is the 80x24 3270 grid; rows/cols are 1-based (your "start row/start
column" coordinates). Field ids have no native tn3270 equivalent, so each field
maps to its (row, col) - see framework/screens.py.

Needs the x3270 suite on PATH: Windows wc3270 (visible) / ws3270 (headless);
Linux CI  x3270 / s3270.
"""
from __future__ import annotations

import os
from datetime import datetime

from py3270 import Emulator


class Terminal:
    def __init__(self, visible: bool = False, timeout: int = 30,
                 evidence_dir: str = "evidence", extra_args=None) -> None:
        # extra_args -> ws3270/wc3270 command line (e.g. -codepage cp1146
        # -accepthostname <cert>); pass cfg.emulator_args.
        self.em = Emulator(visible=visible, timeout=timeout, args=extra_args or None)
        self.timeout = timeout
        self.evidence_dir = evidence_dir
        os.makedirs(self.evidence_dir, exist_ok=True)

    # ---- connection -------------------------------------------------------
    def connect(self, host_port: str) -> None:
        self.em.connect(host_port)
        self.em.wait_for_field()

    def close(self) -> None:
        try:
            self.em.terminate()
        except Exception:
            pass

    # ---- field I/O (1-based row/col) --------------------------------------
    def set_field(self, row: int, col: int, value: str) -> None:
        self.em.move_to(row, col)
        self.em.send_string(str(value))

    def read_field(self, row: int, col: int, length: int) -> str:
        return self.em.string_get(row, col, length).strip()

    def set_field_coord(self, coord, value, name: str = "") -> None:
        """Type value at a (row, col, length) coord from screens.py."""
        if coord is None:
            raise RuntimeError(f"Field coordinate not set for '{name}' - fill it in framework/screens.py")
        row, col, _ = coord
        self.set_field(row, col, value)

    def read_field_coord(self, coord, name: str = "") -> str:
        if coord is None:
            raise RuntimeError(f"Field coordinate not set for '{name}' - fill it in framework/screens.py")
        row, col, length = coord
        return self.read_field(row, col, length)

    # ---- keys -------------------------------------------------------------
    def press_enter(self) -> None:
        self.em.send_enter()
        self.em.wait_for_field()

    def press_pf(self, n: int) -> None:
        self.em.send_pf(n)
        self.em.wait_for_field()

    def press_clear(self) -> None:
        self.em.send_clear()
        self.em.wait_for_field()

    # ---- whole-screen helpers --------------------------------------------
    def screen_rows(self) -> list[str]:
        """24 screen rows as plain strings."""
        data = self.em.exec_command(b"Ascii()").data
        return [d.decode("latin-1") for d in data]

    def screen_text(self) -> str:
        return "\n".join(self.screen_rows())

    def row_text(self, row: int) -> str:
        """1-based row text."""
        rows = self.screen_rows()
        return rows[row - 1] if 1 <= row <= len(rows) else ""

    def screen_contains(self, text: str) -> bool:
        return text.upper() in self.screen_text().upper()

    def save_screen_text(self, name: str) -> str:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        path = os.path.join(self.evidence_dir, f"{stamp}_{safe}.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.screen_text())
        return path
