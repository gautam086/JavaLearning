"""
Word evidence = the python-docx equivalent of your COEUFTFramework cwordTemplate
/ LogStep / CapImgStepDesc / CaptureFailureEvidence output.

Produces:
  - a Test Case header table (ID/Name, Description, Expected Result, Test Account(s))
  - a per-step table: Step N | title ; Step - Expected Result | expected ; Screenshots
  - real green-screen IMAGES under Screenshots (rendered from the live screen,
    green-on-black), each with its CapImgStepDesc tag + description
  - an Overall result line

The screen is rendered to a PNG with Pillow (green text on black) so it reads
like your UFT bitmap evidence. If Pillow or a monospace font is unavailable it
falls back to embedding the screen as monospace text.
"""
from __future__ import annotations

import os
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor

try:
    from PIL import Image, ImageDraw, ImageFont
    _PIL = True
except Exception:
    _PIL = False

_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\cour.ttf",
    "consola.ttf", "cour.ttf",
    "DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]


def _load_font(size=16):
    for c in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(c, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _render_screen_png(rows, path):
    """Render 24x80 screen rows as a green-on-black PNG. Returns path or None."""
    if not _PIL:
        return None
    try:
        font = _load_font(20)   # bigger render -> crisp when scaled into the doc
        try:
            cw = int(font.getlength("M"))
        except Exception:
            cw = 10
        ascent, descent = font.getmetrics()
        ch = ascent + descent
        pad = 8
        width = pad * 2 + cw * 80
        height = pad * 2 + ch * max(len(rows), 24)
        img = Image.new("RGB", (width, height), (0, 0, 0))
        d = ImageDraw.Draw(img)
        for i, line in enumerate(rows):
            d.text((pad, pad + i * ch), line.rstrip("\n"), fill=(0, 230, 0), font=font)
        img.save(path)
        return path
    except Exception:
        return None


class WordEvidence:
    def __init__(self, terminal, tc_id, description="", expected="",
                 org="", account="", evidence_dir="evidence"):
        self.term = terminal
        self.tc_id = tc_id
        self.evidence_dir = evidence_dir
        self.shots_dir = os.path.join(evidence_dir, "_shots")
        os.makedirs(self.shots_dir, exist_ok=True)
        self.doc = Document()
        self.overall_pass = True
        self._step_no = 0
        self._shots_cell = None
        self._shot_seq = 0

        # ---- Test Case header table ----
        hdr = self.doc.add_table(rows=4, cols=2)
        hdr.style = "Table Grid"
        pairs = [
            ("Test Case ID/Name", tc_id),
            ("Description", description or "'--- TODO: Objective of the Test (not currently captured) ---"),
            ("Expected Result", expected or "'--- TODO: Overall Expected Result (not currently captured) ---"),
            ("Test Account(s)", f"ORG: {org} | Account(s): {account}"),
        ]
        for i, (k, v) in enumerate(pairs):
            hdr.rows[i].cells[0].text = k
            hdr.rows[i].cells[1].text = v
        self.doc.add_paragraph("Test Evidence: -")
        if account:
            self.doc.add_heading(f"Account: {account}", level=2)

    # ---- steps -----------------------------------------------------------
    def log_step(self, title, expected, note=""):
        """= LogStep: a step whose evidence (screenshots) will follow."""
        self._new_step_table(title, expected)

    def log_step_no_evidence(self, title, expected, note="N/A - Navigation only"):
        """= LogStepNoEvidence: a step with no screen capture."""
        self._new_step_table(title, expected)
        self._shots_cell.paragraphs[0].add_run(note)

    def capture_step(self, tag, description):
        """= CapImgStepDesc: capture the current screen under the open step."""
        self._shot_seq += 1
        rows = self.term.screen_rows()
        png = _render_screen_png(rows, os.path.join(self.shots_dir, f"{self._shot_seq}_{_safe(tag)}.png"))
        cell = self._shots_cell
        p_tag = cell.add_paragraph()
        p_tag.add_run(f"{self._shot_seq}_{tag}").bold = True
        p_desc = cell.add_paragraph()
        p_desc.add_run(description).italic = True
        # keep the tag + description with the image so a page break can't orphan them
        p_tag.paragraph_format.keep_with_next = True
        p_desc.paragraph_format.keep_with_next = True
        if png:
            # fit the image inside the Screenshots cell so the full 80 columns show
            p_img = cell.add_paragraph()
            p_img.add_run().add_picture(png, width=Inches(5.0))
            p_img.paragraph_format.keep_together = True
        else:
            self._mono(cell.add_paragraph(), self.term.screen_text())

    def capture_failure_evidence(self, title, expected, actual):
        self.overall_pass = False
        cell = self._shots_cell or self.doc.add_table(rows=1, cols=1).rows[0].cells[0]
        r = cell.add_paragraph().add_run(f"FAIL - {title}: expected '{expected}', actual '{actual}'")
        r.bold = True
        r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        self.capture_step("FAILURE", f"{title} - mismatch")

    # ---- verdicts --------------------------------------------------------
    def report_pass(self, step, detail):
        self._verdict(f"PASS - {step}: {detail}", fail=False)

    def report_fail(self, step, detail):
        self.overall_pass = False
        self._verdict(f"FAIL - {step}: {detail}", fail=True)

    # ---- finalise --------------------------------------------------------
    def save(self):
        verdict = "PASS" if self.overall_pass else "FAIL"
        self.doc.add_heading(f"Overall result: {verdict}", level=2)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self.evidence_dir, f"{self.tc_id}_{stamp}_{verdict}.docx")
        self.doc.save(path)
        return path

    # ---- internals -------------------------------------------------------
    def _new_step_table(self, title, expected):
        self._step_no += 1
        self.doc.add_paragraph()   # spacer so each step is a separate block (tables don't merge)
        t = self.doc.add_table(rows=3, cols=2)
        t.style = "Table Grid"
        t.autofit = False
        t.allow_autofit = False
        # narrow label column, wide value/screenshots column (so images aren't clipped)
        for row in t.rows:
            row.cells[0].width = Inches(1.4)
            row.cells[1].width = Inches(5.3)
        t.rows[0].cells[0].text = f"Step {self._step_no}"
        t.rows[0].cells[1].text = title
        t.rows[1].cells[0].text = "Step - Expected Result"
        t.rows[1].cells[1].text = expected
        t.rows[2].cells[0].text = "Screenshots"
        self._shots_cell = t.rows[2].cells[1]
        self._shots_cell.text = ""   # clear default paragraph

    def _verdict(self, text, fail):
        cell = self._shots_cell
        p = cell.add_paragraph() if cell is not None else self.doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        if fail:
            r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)

    def _mono(self, p, text):
        r = p.add_run(text)
        r.font.name = "Consolas"
        r.font.size = Pt(7)


def _safe(name):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in str(name))
