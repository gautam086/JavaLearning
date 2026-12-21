"""
Headless unit test for the ASHI capture parser - no mainframe needed.

Feeds the parser screen text that mirrors the real ASHI contact-history memos
(from the live screenshots) and checks it pulls the right TO value per field and
ignores the BILLING CYCLE / Z306 SMS memos. This is the logic that was wrong in
the first generated version, so it's worth pinning down in CI.
"""
from pages import ashi

PAGE1 = [
    "ASHI (        )            UATC - CREDIT CARDS      PAGE 01   19/12/2026",
    "                           CONTACT HISTORY                    05:06:36",
    "CMS ORG 125   ACCOUNT 9991251500000834248   LOGO STANDARD CREDIT CCA",
    "MR FIRSTLOPO001 LAST",
    "MO1  CF O  O-T-B                 48,761.36   CURR BAL         1,238.64",
    "OSU 19/12/2026  05:03  C  Z305 MEMO          MEMO BAL         1,238.64",
    "000 9125000000102560477",
    "    OWNER ADDRESS                COUNTRY CODE",
    "    FROM : GBR",
    "    TO   : GBR",
    "",
    "OSU 19/12/2026  05:03  C  Z305 MEMO",
    "000 9125000000102560477",
    "    OWNER ADDRESS                POSTAL CODE",
    "    FROM : KY99 4BS",
    "    TO   : ABCD 4BS",
    "",
    "PF1=ASMU   PF2=ASMW   PF3=*TOP*   PF4=ASTQ   PF5=*BWD*   PF6=*FWD*",
]

PAGE2 = [
    "ASHI (        )            UATC - CREDIT CARDS      PAGE 02   19/12/2026",
    "                           CONTACT HISTORY                    05:14:19",
    "CMS ORG 125   ACCOUNT 9991251500000834248   LOGO STANDARD CREDIT CCA",
    "OSU 19/12/2026  05:03  C  Z305 MEMO",
    "000 9125000000102560477",
    "    OWNER ADDRESS                ADDRESS 1",
    "    FROM : CARD SERVICES",
    "    TO   : ADDLINE1",
    "",
    "CMS 17/12/2026  18:17  C  Z306 PAYMENT OVERDUE SMS",
    "125 REVIEW=00/00/0000 00:00 LTR=     LTRO=000",
    "    WE HAVE ATTEMPTED TO SEND AN SMS TO NOTIFY THE BUSINESS REP",
    "",
    "OSU 17/12/2026  07:30  C  Z305 MEMO",
    "000 9991251500000834248",
    "    BILLING CYCLE UPDATES          BILLING CYCLE",
    "    FROM : 20",
    "    TO   : 26",
    "PF1=ASMU   PF2=ASMW   PF3=*TOP*   PF4=ASTQ   PF5=*BWD*   PF6=*FWD*",
]


class FakeTerminal:
    def __init__(self, pages):
        self.pages = pages
        self.i = 0

    def screen_rows(self):
        return self.pages[min(self.i, len(self.pages) - 1)]

    def press_pf(self, n):
        self.i += 1


def test_ashi_capture_parses_to_values():
    # last page repeats so the PF6 loop detects the end
    term = FakeTerminal([PAGE1, PAGE2, PAGE2])
    captured = ashi.capture_address_updates(term, evidence=None)

    assert captured["COUNTRYCODE"] == "GBR"
    assert captured["POSTALCODE"] == "ABCD 4BS"
    assert captured["ADDRESSLINE1"] == "ADDLINE1"
    # BILLING CYCLE memo must be ignored (no OWNER ADDRESS line)
    assert captured["CITY"] == ""
    assert captured["COUNTY"] == ""


def test_ashi_compare_matches_and_mismatches():
    captured = {"COUNTRYCODE": "GBR", "POSTALCODE": "ABCD 4BS", "ADDRESSLINE1": "ADDLINE1"}
    # actual read on ARQN - POSTALCODE differs -> overall should fail
    actuals = {"COUNTRYCODE": "gbr", "POSTALCODE": "KY99 4BS", "ADDRESSLINE1": "ADDLINE1"}
    assert ashi.compare_to_actual(captured, actuals, evidence=None) is False

    actuals_ok = {"COUNTRYCODE": "GBR", "POSTALCODE": "ABCD 4BS", "ADDRESSLINE1": "addline1"}
    assert ashi.compare_to_actual(captured, actuals_ok, evidence=None) is True
