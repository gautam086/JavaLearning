# FirstVision suite on pytest + py3270 (+ Playwright) — TC1 parity build

Migration foundation + **TC1_ACCOUNT_STATUS** fully ported from UFT, as the
parity yardstick: run it against the same data as the UFT TC and diff the Word
evidence + pass/fail. TC1 is inquiry-only (ARIQ), so it needs the fewest
coordinates and is the quickest thing to get green. **TC71_ADDRESS_CHANGE_ALERT**
is also included as a richer, multi-screen example. Same tn3270 path you use
through Reflection Desktop, driven from Python instead of UFT. One runner
(**pytest**); Playwright plugs in for the Mobius web + API tests that live next
to the mainframe tests.

## Layout (mirrors COEUFTFramework)
```
framework/           the generic libs
  config.py          Settings from .env (host/port + secrets, nothing in code)
  terminal.py        py3270 wrapper = your TE object model
  screens.py         field_id -> (row,col,len) maps   <-- fill from ariq_fields.txt
  data.py            DataTable equivalent (reads the Excel data sheet)
  evidence.py        Word evidence = LogStep / CapImgStepDesc / cwordTemplate
  session.py         connect only; signon kept out for now
pages/               the screen function libraries
  ariq.py arqb.py arqn.py armn.py ashi.py
tests/
  test_tc1_account_status.py          fully migrated TC1 (data-driven over ORG) — the anchor
  test_tc71_address_change_alert.py   richer multi-screen example (TC71)
  test_ashi_parser.py                 headless proof of the ASHI capture logic
data/
  TC1_TestData.xlsx   ORG 125 / 198 rows (= the TestPack)
  TC71_TestData.xlsx  data for the TC71 example
```

## UFT -> here, at a glance
| UFT | this build |
|---|---|
| `.TeField("field id:=X").CoETESet "Y"` | `term.set_field(row,col,"Y")` |
| `.SendKey TE_PF6` | `term.press_pf(6)` |
| `DataTable("COL", dtLocalSheet)` | `data["COL"]` from `framework/data.py` |
| `RunTC` / `ProcessAllLocalRows` loop | `@pytest.mark.parametrize` over data rows |
| `LogStep` / `CapImgStepDesc` / `CaptureFailureEvidence` | `framework/evidence.py` (python-docx) |
| `Reporter.ReportEvent micPass/micFail` | `assert` + `evidence.report_pass/fail` |
| `ARIQ_Functions.qfl`, `ARSD_Functions.qfl`, … | `pages/*.py` |

## What already works with no mainframe
```bash
pip install -r requirements.txt
pytest tests/test_ashi_parser.py -o addopts=""   # 2 pass — proves the ASHI capture logic
```

## Signon is kept OUT for now
Like TC0 is separate in UFT, the harness assumes the session is **already signed
in** and sitting on a screen — no user/password/TOTP in the test flow. Because
py3270 makes a fresh tn3270 connect (it doesn't share your Reflection session),
use one of:
  * `MANUAL_SIGNON=1` with `VISIBLE=1` and `pytest -s` — it connects, pauses for
    you to sign in by hand once, then automates from the screen you leave it on.
  * a region/session that already lands on a usable screen.
Set `START_SCREEN_MARKER` (e.g. `CREDIT CARDS`) to assert you're on the right
screen before the test drives.

## To run TC1 for real
1. Install the **x3270 suite** (Windows: wc3270 -> gives ws3270; Linux CI: `apt-get install x3270`).
2. `cp .env.example .env` and set `FISERV_HOST`/`FISERV_PORT` (creds optional — unused for now).
3. **Fill the coordinates** — the only real gap, same `ariq_fields.txt` dependency the UFT side had:
   `framework/screens.py` — TC1 needs only four (ARIQ Org / Account / Status / command); the ARMN/ARQN field ids are for the TC71 example.
4. Get the session to a screen (manual signon), then `VISIBLE=1 pytest -s -k tc1`.
   Evidence Word docs + `report.html` land in `evidence/`.

## Honest scope
- **Behaviour & coverage** port 1:1 (screens, data, validations, pass/fail).
- **Evidence** is rebuilt in python-docx to match your Word template — close, not byte-identical; green-screen "screenshots" are captured as screen text (swap to a wc3270 window grab later if you need images).
- There is **no mechanical transpiler** — each TC is re-authored on this shared foundation (AI-assisted, like TC1 here). Build the foundation once, then migrate TC by TC.

## Next (the Playwright half)
Add `pytest-playwright` and drop Mobius web tests / API tests under `tests/` — they
run in the same `pytest` invocation and the same HTML report as the mainframe tests.
