"""
Enumerate the current screen's fields -> the (row, col) to put in screens.py.
The py3270 equivalent of your UFT ChildObjects / ariq_fields.txt dump.

Run it, then in the wc3270 window sign in and navigate to the ARIQ screen,
then press Enter here. It prints:
  1) the whole screen with a column ruler and 1-based row numbers
  2) every INPUT (unprotected) field's start position, in Tab order

Coordinates are 1-based (row, col) - the same base screens.py / set_field use.
"""
from framework import Settings, Terminal


def _i(b):
    return int(b.decode() if isinstance(b, (bytes, bytearray)) else b)


cfg = Settings()
t = Terminal(visible=True, timeout=30, extra_args=cfg.emulator_args)
t.connect(cfg.connect_host)

input("\n>>> In the wc3270 window: sign in and navigate to the ARIQ screen, "
      "then press Enter here... ")

em = t.em
rows = t.screen_rows()

# --- screen with a column ruler (tens + units) and 1-based row numbers ----
tens = "".join(str((c // 10) % 10) if c % 10 == 0 else " " for c in range(1, 81))
units = "".join(str(c % 10) for c in range(1, 81))
print("\n      " + tens)
print("      " + units)
for i, row in enumerate(rows, start=1):
    print(f"{i:3}:  {row}")

# --- input fields in Tab order -> exact start positions (1-based) ---------
print("\nINPUT fields (Tab order). (row, col) are 1-based = what screens.py uses:")
em.exec_command(b"Home")
seen = set()
for _ in range(80):
    st = em.status
    r = _i(st.cursor_row) + 1     # status cursor is 0-based -> 1-based
    c = _i(st.cursor_col) + 1
    if (r, c) in seen:
        break
    seen.add((r, c))
    left = t.row_text(r)[:c - 1].rstrip()[-30:]   # label just left of the field
    print(f"  ({r:>2}, {c:>2})   label-left: '{left}'")
    em.exec_command(b"Tab")

t.close()
print("\nDone. Fill framework/screens.py from the list above.")
