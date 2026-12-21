"""
Word evidence = the python-docx equivalent of your LogStep / CapImgStepDesc /
cwordTemplate / CaptureFailureEvidence stack.

Produces a per-step Word document: each step gets a table (Step, Title,
Expected, Result) and the captured green-screen text is embedded in monospace
under it - the analogue of your embedded screenshots. For a true image grab of
the wc3270 window you can later swap capture_step() to paste a .png; the screen
text is captured the same way regardless.
"""
from __future__ import annotations

import os
from datetime import datetime

from docx import Document
from docx.shared import Pt, RGBColor


class WordEvidence:
    def __init__(self, terminal, tc_name: str, evidence_dir: str = "evidence") -> None:
        self.term = terminal
        self.tc_name = tc_name
        self.evidence_dir = evidence_dir
        os.makedirs(evidence_dir, exist_ok=True)
        self.doc = Document()
        self.doc.add_heading(f"Test Evidence - {tc_name}", level=0)
        self.doc.add_paragraph(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self._step_no = 0
        self.overall_pass = True

    # ---- steps -----------------------------------------------------------
    def log_step(self, title: str, expected: str, note: str = "") -> None:
        """= LogStep: open a step with its pre-req / expected result."""
        self._step_no += 1
        t = self.doc.add_table(rows=1, cols=2)
        t.style = "Table Grid"
        t.rows[0].cells[0].text = f"Step {self._step_no}"
        t.rows[0].cells[1].text = title
        self._kv("Expected result", expected)
        if note:
            self._kv("Note", note)

    def log_step_no_evidence(self, title: str, expected: str, note: str = "") -> None:
        """= LogStepNoEvidence: a navigation-only step, no screen capture."""
        self.log_step(title, expected, note)

    def capture_step(self, tag: str, description: str) -> None:
        """= CapImgStepDesc: capture the current screen under the open step."""
        self.term.save_screen_text(tag)
        self._kv(description, "")
        self._mono(self.term.screen_text())

    def capture_failure_evidence(self, title: str, expected: str, actual: str) -> None:
        """= CaptureFailureEvidence: mark a failure point with the screen."""
        self.overall_pass = False
        self._kv(f"FAIL - {title}", f"Expected: {expected} | Actual: {actual}", fail=True)
        self._mono(self.term.screen_text())

    # ---- verdicts (= Reporter.ReportEvent) -------------------------------
    def report_pass(self, step: str, detail: str) -> None:
        self._kv(f"PASS - {step}", detail)

    def report_fail(self, step: str, detail: str) -> None:
        self.overall_pass = False
        self._kv(f"FAIL - {step}", detail, fail=True)

    # ---- finalise --------------------------------------------------------
    def save(self) -> str:
        verdict = "PASS" if self.overall_pass else "FAIL"
        self.doc.add_heading(f"Overall result: {verdict}", level=1)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self.evidence_dir, f"{self.tc_name}_{stamp}_{verdict}.docx")
        self.doc.save(path)
        return path

    # ---- internals -------------------------------------------------------
    def _kv(self, k: str, v: str, fail: bool = False) -> None:
        p = self.doc.add_paragraph()
        run = p.add_run(f"{k}: ")
        run.bold = True
        if fail:
            run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        if v:
            p.add_run(v)

    def _mono(self, text: str) -> None:
        p = self.doc.add_paragraph()
        run = p.add_run(text)
        run.font.name = "Consolas"
        run.font.size = Pt(7)
