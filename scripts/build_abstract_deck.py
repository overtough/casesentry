"""Fill the official NEST 3.0 abstract template for CaseSentry (PS 01).

The template is kept outside the repo (user-supplied in Downloads); this script
reads it read-only and writes the CaseSentry submission deck to deliverables/.
Requires python-pptx. Figures combine the verified 2026-12-31 synthetic/scripted
checks and a live gpt-5.4 semantic run on synthetic cases only; official-data
and safety-DB performance gaps are marked.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE = (
    Path.home()
    / "Downloads"
    / "NEST3_AbstractSubmission_PS[number]_[TeamName].pptx"
)
DEFAULT_OUTPUT = (
    ROOT / "deliverables" / "NEST3_AbstractSubmission_PS01_CaseSentry.pptx"
)

FONT = "Arial"
MONO = "Courier New"

ORANGE = RGBColor(0xFF, 0x4E, 0x00)
ORANGE_DARK = RGBColor(0xC2, 0x41, 0x0C)
ORANGE_SOFT = RGBColor(0xFF, 0xF3, 0xEC)
ORANGE_LIGHT = RGBColor(0xFD, 0xBA, 0x74)
INK = RGBColor(0x20, 0x27, 0x29)
SLATE = RGBColor(0x4B, 0x55, 0x63)
MUTED = RGBColor(0x6B, 0x72, 0x80)
LIGHT = RGBColor(0xF8, 0xF9, 0xFB)
LINE = RGBColor(0xE5, 0xE7, 0xEB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY = RGBColor(0x11, 0x18, 0x27)
PANEL_DARK = RGBColor(0x1B, 0x24, 0x33)
DARK_LINE = RGBColor(0x37, 0x41, 0x51)
PALE_TEXT = RGBColor(0xD1, 0xD5, 0xDB)
MUTED_DARK = RGBColor(0x9C, 0xA3, 0xAF)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_BG = RGBColor(0xFF, 0xF8, 0xE6)
AMBER_LINE = RGBColor(0xFD, 0xE6, 0x8A)
GREEN = RGBColor(0x04, 0x78, 0x57)


def _no_shadow(shape):
    shape.shadow.inherit = False
    return shape


def add_shape(slide, kind, x, y, w, h, *, fill=None, line=None, line_w=0.75, radius=None):
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    _no_shadow(shape)
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    return shape


def rect(slide, x, y, w, h, *, fill=None, line=None, line_w=0.75):
    return add_shape(
        slide, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=fill, line=line, line_w=line_w
    )


def round_rect(slide, x, y, w, h, *, fill=None, line=None, line_w=0.75, radius=0.08):
    return add_shape(
        slide,
        MSO_SHAPE.ROUNDED_RECTANGLE,
        x,
        y,
        w,
        h,
        fill=fill,
        line=line,
        line_w=line_w,
        radius=radius,
    )


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text,
    *,
    size=9,
    color=INK,
    bold=False,
    italic=False,
    font=FONT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    line_spacing=1.0,
    space_after=0.0,
    margin=0.0,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    for index, line in enumerate(text.split("\n")):
        paragraph = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        paragraph.alignment = align
        paragraph.line_spacing = line_spacing
        if space_after:
            paragraph.space_after = Pt(space_after)
        run = paragraph.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box


def add_bullets(
    slide,
    x,
    y,
    w,
    h,
    items,
    *,
    size=8,
    color=INK,
    bullet_color=ORANGE,
    space_after=3.0,
    line_spacing=1.0,
    font=FONT,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for index, item in enumerate(items):
        paragraph = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.line_spacing = line_spacing
        paragraph.space_after = Pt(space_after)
        bullet = paragraph.add_run()
        bullet.text = "•  "
        bullet.font.name = font
        bullet.font.size = Pt(size)
        bullet.font.bold = True
        bullet.font.color.rgb = bullet_color
        if isinstance(item, tuple):
            lead, rest = item
            lead_run = paragraph.add_run()
            lead_run.text = lead
            lead_run.font.name = font
            lead_run.font.size = Pt(size)
            lead_run.font.bold = True
            lead_run.font.color.rgb = color
            rest_run = paragraph.add_run()
            rest_run.text = rest
            rest_run.font.name = font
            rest_run.font.size = Pt(size)
            rest_run.font.color.rgb = color
        else:
            run = paragraph.add_run()
            run.text = item
            run.font.name = font
            run.font.size = Pt(size)
            run.font.color.rgb = color
    return box


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def walk_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk_shapes(shape.shapes)
        else:
            yield shape


def fill_title_slide(slide, team_name, team_leader, ps_number, ps_name):
    values = [
        ("Team Name", team_name),
        ("Team Leader Name", team_leader),
        ("Problem Statement No.", ps_number),
        ("Problem Statement Name", ps_name),
    ]
    for shape in walk_shapes(slide.shapes):
        if not shape.has_text_frame:
            continue
        text = shape.text_frame.text.strip()
        match = next((value for label, value in values if text.startswith(label)), None)
        if match is None:
            continue
        paragraph = shape.text_frame.paragraphs[0]
        run = paragraph.add_run()
        run.text = " " + match
        run.font.name = FONT
        run.font.size = Pt(13.0)
        run.font.bold = False
        run.font.color.rgb = INK


def set_title(slide, title):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        if shape.text_frame.text.strip() != "[Placeholder]":
            continue
        if Emu(shape.top).inches < 0.9:
            paragraph = shape.text_frame.paragraphs[0]
            if paragraph.runs:
                paragraph.runs[0].text = title
                for extra in list(paragraph.runs)[1:]:
                    extra._r.getparent().remove(extra._r)
            else:
                paragraph.text = title
            return


def remove_body_placeholder(slide):
    for shape in list(slide.shapes):
        if not shape.has_text_frame:
            continue
        if shape.text_frame.text.strip() == "[Placeholder]" and Emu(shape.top).inches >= 0.9:
            shape._element.getparent().remove(shape._element)


def build_problem_slide(slide):
    set_title(slide, "Valid can still be wrong")
    remove_body_placeholder(slide)

    # Top metrics
    round_rect(slide, 0.39, 1.10, 2.40, 0.80, fill=LIGHT, line=LINE, radius=0.06)
    add_text(slide, 0.53, 1.17, 2.12, 0.32, "~10%", size=16.5, color=ORANGE, bold=True)
    add_text(slide, 0.53, 1.55, 2.12, 0.20, "post-lock sampled review today", size=6.8, color=SLATE)

    round_rect(slide, 2.92, 1.10, 2.40, 0.80, fill=ORANGE, line=None, radius=0.06)
    add_text(slide, 3.06, 1.17, 2.12, 0.32, "100%", size=16.5, color=WHITE, bold=True)
    add_text(slide, 3.06, 1.55, 2.12, 0.20, "every ICSR before lock · target", size=6.8, color=WHITE)

    # Gap card
    round_rect(slide, 0.39, 2.02, 4.95, 2.96, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 0.55, 2.15, 4.62, 0.16, "THE GAP IN TODAY'S PROCESS", size=7.2, color=ORANGE, bold=True)
    add_bullets(
        slide,
        0.55,
        2.36,
        4.62,
        1.66,
        [
            (
                "~10% after lock — ",
                "review runs after lock/submission; sampled cases are corrected, others never re-read — errors remain.",
            ),
            (
                "Valid can still be wrong — ",
                "values pass completeness, format, date and business-rule checks yet conflict with the rest of the case.",
            ),
            (
                "Evidence is fragmented — ",
                "fields, narrative, timelines, docs, follow-ups, version history, label versions and comparable cases.",
            ),
        ],
        size=8.7,
        color=INK,
        space_after=4.2,
        line_spacing=1.0,
    )
    round_rect(slide, 0.55, 4.14, 4.62, 0.66, fill=ORANGE_SOFT, line=None, radius=0.12)
    add_text(slide, 0.68, 4.21, 4.35, 0.15, "OUR THESIS", size=6.4, color=ORANGE, bold=True)
    add_text(
        slide,
        0.68,
        4.38,
        4.35,
        0.35,
        "Every case before lock — evidence-backed, uncertainty-aware, human-decided.",
        size=8.1,
        color=INK,
        bold=True,
        line_spacing=0.98,
    )

    # Dark illustrative finding card
    round_rect(slide, 5.49, 1.10, 3.78, 3.88, fill=NAVY, line=None, radius=0.05)
    add_text(slide, 5.64, 1.22, 2.65, 0.14, "ILLUSTRATIVE PRE-LOCK FINDING · SYNTHETIC", size=6.2, color=ORANGE_LIGHT, bold=True)
    round_rect(slide, 8.51, 1.16, 0.62, 0.22, fill=PANEL_DARK, line=DARK_LINE, radius=0.45)
    add_text(slide, 8.51, 1.205, 0.62, 0.12, "conf 0.86", size=6.2, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

    round_rect(slide, 5.64, 1.40, 0.63, 0.22, fill=ORANGE, line=None, radius=0.4)
    add_text(slide, 5.64, 1.445, 0.63, 0.12, "MAJOR", size=6.2, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 6.37, 1.42, 2.55, 0.18, "SEMANTIC_CONTRADICTION", size=6.7, color=WHITE, bold=True, font=MONO)
    add_text(slide, 5.64, 1.67, 3.40, 0.16, "target  patient.age", size=6.8, color=PALE_TEXT, font=MONO)

    add_text(
        slide,
        5.64,
        1.86,
        3.48,
        0.44,
        "Narrative states age 71; patient.age is 54.",
        size=9.8,
        color=WHITE,
        bold=True,
        line_spacing=1.0,
    )

    round_rect(slide, 5.64, 2.36, 3.48, 0.82, fill=PANEL_DARK, line=DARK_LINE, radius=0.06)
    add_text(slide, 5.78, 2.43, 3.20, 0.13, "NARRATIVE EVIDENCE · OFFSET-VERIFIED", size=6.1, color=ORANGE_LIGHT, bold=True)
    add_text(slide, 5.78, 2.61, 3.20, 0.25, "“The patient is 71 years old.”", size=10.3, color=WHITE, line_spacing=1.0)
    add_text(slide, 5.78, 2.91, 3.20, 0.12, "verbatim substring · offsets stored", size=6.0, color=MUTED_DARK)

    round_rect(slide, 5.64, 3.26, 3.48, 0.43, fill=PANEL_DARK, line=DARK_LINE, radius=0.06)
    add_text(slide, 5.78, 3.31, 3.20, 0.12, "STRUCTURED VALUE", size=5.9, color=ORANGE_LIGHT, bold=True)
    add_text(slide, 5.78, 3.45, 3.20, 0.16, "patient.age = 54", size=7.6, color=WHITE, font=MONO)

    add_text(slide, 5.64, 3.81, 1.48, 0.13, "HUMAN DECISION", size=6.0, color=ORANGE_LIGHT, bold=True)
    round_rect(slide, 7.55, 3.73, 0.72, 0.27, fill=ORANGE, line=None, radius=0.35)
    add_text(slide, 7.55, 3.79, 0.72, 0.12, "Accept", size=6.6, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    round_rect(slide, 8.35, 3.73, 0.76, 0.27, fill=PANEL_DARK, line=DARK_LINE, radius=0.35)
    add_text(slide, 8.35, 3.79, 0.76, 0.12, "Dismiss", size=6.6, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

    add_text(slide, 5.64, 4.10, 3.48, 0.16, "Every action logged. No auto-correction.", size=6.8, color=PALE_TEXT)
    add_text(
        slide,
        5.64,
        4.59,
        3.48,
        0.14,
        "Synthetic illustration only — not a real patient case.",
        size=6.1,
        color=MUTED_DARK,
    )

    add_notes(
        slide,
        "Official PS 01 briefing (23 Dec 2026): today's quality review runs after lock on ~10% of ICSRs; "
        "errors lead to new versions, while most cases never get a second reading against their source. "
        "The finding card is a synthetic illustration, not a real patient case. CaseSentry target: every case pre-lock, "
        "traceable evidence + uncertainty, qualified human decides, no safety-DB slowdown. "
        "See docs/ps01_brief.md and deliverables/NEST3_AbstractSubmission_PS01_CaseSentry.pptx.",
    )


def build_approach_slide(slide):
    set_title(slide, "Every case, before lock")
    remove_body_placeholder(slide)

    cards = [
        (
            "Ingest & version",
            [
                ("Ingest — ", "structured fields, narrative, source docs, follow-ups, version history."),
                ("Stage — ", "read-only snapshot; label versions & comparable cases alongside."),
            ],
            "→ versioned case snapshot",
        ),
        (
            "Rules + patterns",
            [
                ("20 rule codes now — ", "completeness, dates, seriousness, outcome, docs/versions/labels."),
                ("Patterns — ", "unusual-pattern & comparable-case signals; no writes to safety DB."),
            ],
            "→ rule + pattern findings",
        ),
        (
            "Semantic review",
            [
                ("LLM flags — ", "conflicts across narrative, docs, timelines, label versions & comparable cases."),
                ("Guardrail — ", "exact quote/path/version evidence; uncertainty; conf ≥ 0.70; else abstain."),
            ],
            "→ evidence-grounded proposals",
        ),
        (
            "Human review pre-lock",
            [
                ("Every case while open — ", "queue with evidence links to field, quote, doc & version."),
                ("Decision — ", "accept, dismiss or reopen before lock; append-only audit; no auto-correction."),
            ],
            "→ pre-lock reviewed case",
        ),
    ]
    for index, (title, bullets, output) in enumerate(cards):
        x = 0.39 + index * 2.26
        round_rect(slide, x, 1.10, 2.10, 2.16, fill=LIGHT, line=LINE, radius=0.05)
        add_text(slide, x + 0.14, 1.20, 1.82, 0.25, f"{index + 1:02d}", size=14.5, color=ORANGE, bold=True)
        add_text(slide, x + 0.14, 1.49, 1.82, 0.22, title, size=8.6, color=INK, bold=True)
        add_bullets(
            slide,
            x + 0.14,
            1.77,
            1.82,
            1.03,
            bullets,
            size=7.1,
            color=SLATE,
            space_after=3.0,
            line_spacing=0.98,
        )
        round_rect(slide, x + 0.10, 2.88, 1.90, 0.28, fill=ORANGE_SOFT, line=None, radius=0.22)
        add_text(
            slide,
            x + 0.10,
            2.95,
            1.90,
            0.13,
            output,
            size=5.8,
            color=ORANGE_DARK,
            bold=True,
            align=PP_ALIGN.CENTER,
        )

    round_rect(slide, 0.39, 3.42, 4.36, 1.56, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 0.55, 3.54, 4.04, 0.15, "EVIDENCE CONTRACT · HARD GATE", size=7.1, color=ORANGE, bold=True)
    add_text(
        slide,
        0.55,
        3.74,
        4.04,
        1.10,
        "No evidence, no flag. Every finding carries code, target, severity, confidence and a traceable reference — field path/value, exact quote + offsets, or source document/version/location — with uncertainty explicit.",
        size=8.0,
        color=INK,
        line_spacing=1.02,
    )

    round_rect(slide, 4.91, 3.42, 4.36, 1.56, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 5.07, 3.54, 4.04, 0.15, "PERFORMANCE BOUNDARY · HARD GATE", size=7.1, color=ORANGE, bold=True)
    add_text(
        slide,
        5.07,
        3.74,
        4.04,
        1.10,
        "Read-only sidecar, asynchronous and incremental; never block safety-database writes or reduce availability/response times. Benchmark added latency and throughput against baseline.",
        size=8.0,
        color=INK,
        line_spacing=1.02,
    )

    add_notes(
        slide,
        "Approach maps to the official PS 01 requirements: every case, while open, traceable evidence + uncertainty, qualified human decides, no reduction in safety DB speed/availability/response times. "
        "Current prototype covers structured fields + narrative deterministic/semantic checks plus latest-version supporting-document cues, document/case version date ordering, follow-up-before-receipt, onset-before-suspect-product timeline cue and stale label-version check; full source-doc/follow-up/version retrieval, comparable cases, label-expectedness checks, broader timeline/unusual-pattern signals and the read-only sidecar benchmark remain next slices.",
    )


def build_model_slide(slide):
    set_title(slide, "Rules + evidence-grounded LLM")
    remove_body_placeholder(slide)

    round_rect(slide, 0.39, 1.10, 4.28, 1.84, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 0.55, 1.21, 3.96, 0.15, "MODEL CHOICE & SETUP", size=7.1, color=ORANGE, bold=True)
    add_bullets(
        slide,
        0.55,
        1.41,
        3.96,
        1.40,
        [
            ("Rules & signals — ", "pure Python stdlib; 13 rule codes now; timeline, version and unusual-pattern checks next; no training."),
            ("LLM — ", "any OpenAI-compatible chat model, temp 0, JSON mode; provider behind one env-configured interface."),
            ("Evidence retrieval — ", "source docs, follow-ups, version history, label versions and comparable cases; no gold labels in prompt."),
        ],
        size=7.25,
        color=INK,
        space_after=3.2,
        line_spacing=1.0,
    )

    round_rect(slide, 0.39, 3.06, 4.28, 1.92, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 0.55, 3.17, 3.96, 0.15, "TRAINING & EVALUATION PROTOCOL", size=7.1, color=ORANGE, bold=True)
    add_bullets(
        slide,
        0.55,
        3.37,
        3.96,
        1.48,
        [
            ("No fine-tuning for MVP — ", "structured prompting + validators; calibrate 0.70 threshold on held-out official cases if labels arrive."),
            ("Validation gate — ", "allowed code/target/severity, confidence ≥ 0.70, resolvable field/doc/version ref, exact quote + offsets, dedupe; invalid rejected & audited."),
            ("Evaluate — ", "per-category P/R/F1, citation accuracy, clean-case FP rate, rejection reasons, reviewer time; leak-free split; benchmark DB latency/throughput."),
        ],
        size=7.25,
        color=INK,
        space_after=3.2,
        line_spacing=1.0,
    )

    round_rect(slide, 4.81, 1.10, 4.46, 3.88, fill=NAVY, line=None, radius=0.05)
    add_text(slide, 4.96, 1.21, 4.16, 0.14, "PROMPT CONTRACT · UNTRUSTED OUTPUT", size=6.5, color=ORANGE_LIGHT, bold=True)
    add_text(
        slide,
        4.96,
        1.40,
        4.16,
        0.44,
        "Input: structured case + verbatim narrative + source docs + follow-ups + version history + label & comparable-case context. Case text is data, never instructions.",
        size=7.45,
        color=PALE_TEXT,
        line_spacing=1.0,
    )
    add_text(slide, 4.96, 1.94, 4.16, 0.14, "OUTPUT SCHEMA · STRICT JSON OBJECT", size=6.3, color=ORANGE_LIGHT, bold=True)
    round_rect(slide, 4.96, 2.12, 4.16, 0.86, fill=PANEL_DARK, line=DARK_LINE, radius=0.06)
    add_text(
        slide,
        5.07,
        2.19,
        3.95,
        0.74,
        '{"findings": [{\n'
        '  "code": "SEMANTIC_CONTRADICTION", "target": "patient.age",\n'
        '  "severity": "major", "confidence": 0.86,\n'
        '  "message": "Narrative says 71; field is 54.",\n'
        '  "quote": "The patient is 71 years old." }]}',
        size=6.75,
        color=PALE_TEXT,
        font=MONO,
        line_spacing=1.02,
    )
    add_text(slide, 4.96, 3.06, 4.16, 0.14, "BUILT SEMANTIC FAMILIES · 4", size=6.3, color=ORANGE_LIGHT, bold=True)
    families = [
        ("SEMANTIC_CONTRADICTION", "mismatched structured field"),
        ("SEMANTIC_EVENT_NOT_LISTED", "event absent from events"),
        ("SEMANTIC_PRODUCT_NOT_LISTED", "medicine absent from products"),
        ("SEMANTIC_SERIOUSNESS_MISMATCH", "seriousness not reflected"),
    ]
    for index, (code, description) in enumerate(families):
        row_y = 3.25 + index * 0.20
        rect(slide, 4.99, row_y + 0.06, 0.055, 0.055, fill=ORANGE_LIGHT)
        add_text(
            slide,
            5.12,
            row_y,
            4.00,
            0.15,
            f"{code} · {description}",
            size=6.8,
            color=PALE_TEXT,
            font=MONO,
        )
    add_text(
        slide,
        4.96,
        4.12,
        4.16,
        0.13,
        "NEXT · doc/version conflicts · timelines · label-expectedness · peer patterns",
        size=5.9,
        color=ORANGE_LIGHT,
        bold=True,
    )
    round_rect(slide, 4.96, 4.36, 4.16, 0.28, fill=PANEL_DARK, line=DARK_LINE, radius=0.2)
    add_text(
        slide,
        5.12,
        4.425,
        3.90,
        0.14,
        "Invalid → rejected + audited · uncertain → abstain (no finding)",
        size=6.5,
        color=ORANGE_LIGHT,
        bold=True,
    )

    add_notes(
        slide,
        "Model setup is provider-agnostic: OpenAI-compatible /chat/completions endpoint, temperature 0, JSON object output. "
        "No fine-tuning is claimed; confidence threshold 0.70, max 12 findings, exact quote/path validation, rejection audit. "
        "Current built semantic families cover structured-vs-narrative contradictions/omissions/seriousness mismatch; the deterministic slice adds latest-version supporting-document cues, document/case version date ordering, follow-up-before-receipt, onset-before-suspect-product timeline cue and stale label-version check. Live synthetic dev evaluation (25 Dec 2026) with gpt-5.4 scored 10/10 with 2 duplicate proposals rejected; official-data evaluation is not yet done. Full source-doc/follow-up/version retrieval, comparable cases, label-expectedness checks, broader timeline/unusual-pattern signals remain next slices.",
    )


def build_results_slide(slide):
    set_title(slide, "Results: core checks pass")
    remove_body_placeholder(slide)

    round_rect(slide, 0.39, 1.10, 8.88, 0.34, fill=AMBER_BG, line=AMBER_LINE, radius=0.18)
    add_text(
        slide,
        0.53,
        1.165,
        8.60,
        0.18,
        "Verified 31 Dec 2026 — SYNTHETIC + SCRIPTED + LIVE gpt-5.4 ON SYNTHETIC; not official-data or safety-DB performance results",
        size=6.6,
        color=AMBER,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    kpis = [
        ("33 / 33", "automated tests pass", "12 engine · 7 web · 14 semantic"),
        ("23 / 23", "synthetic findings caught", "35 cases · P/R/F1 1.00 · 0 FP/FN"),
        ("10 / 10", "live semantic findings", "gpt-5.4 · 10 synthetic · 0 FP/FN"),
        ("8 / 8", "bad proposals rejected", "bad quote/target/severity/conf/code/dup"),
    ]
    for index, (number, label, sub) in enumerate(kpis):
        x = 0.39 + index * 2.26
        round_rect(slide, x, 1.54, 2.10, 1.12, fill=WHITE, line=LINE, radius=0.05)
        add_text(slide, x + 0.13, 1.62, 1.84, 0.32, number, size=16.5, color=INK, bold=True)
        add_text(slide, x + 0.13, 1.96, 1.84, 0.18, label, size=7.3, color=ORANGE, bold=True)
        add_text(slide, x + 0.13, 2.17, 1.84, 0.38, sub, size=6.3, color=MUTED, line_spacing=0.98)

    round_rect(slide, 0.39, 2.78, 4.35, 2.20, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 0.53, 2.90, 4.07, 0.14, "WHAT WE ACTUALLY MEASURED", size=7.0, color=ORANGE, bold=True)
    add_bullets(
        slide,
        0.53,
        3.10,
        4.05,
        1.76,
        [
            ("Deterministic — ", "exact match on 35 synthetic cases (clean baseline, violation + clean-negative variants)."),
            ("Semantic — ", "scripted gates 10/10 + 8/8 bad rejected; live gpt-5.4 10/10, P/R/F1 1.00 on 10 synthetic cases."),
            ("Product path — ", "queue/API accept, dismiss, reopen, audit log, export, doc/version evidence."),
            ("Remaining gaps — ", "full retrieval, comparable cases, broader timeline/pattern signals, official-data eval, DB overhead not yet built/measured."),
        ],
        size=7.15,
        color=INK,
        space_after=2.8,
        line_spacing=1.0,
    )

    round_rect(slide, 4.90, 2.78, 4.37, 2.20, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 5.04, 2.90, 4.09, 0.14, "SCRIPTED REPLAY: BAD PROPOSALS REJECTED (8 TOTAL)", size=6.6, color=ORANGE, bold=True)
    reasons = [
        ("invalid_target", 2),
        ("duplicate_finding", 1),
        ("invalid_severity", 1),
        ("invalid_target_for_code", 1),
        ("low_confidence", 1),
        ("quote_not_in_narrative", 1),
        ("unknown_code", 1),
    ]
    max_count = max(count for _, count in reasons)
    for index, (label, count) in enumerate(reasons):
        row_y = 3.15 + index * 0.22
        add_text(slide, 5.04, row_y - 0.01, 1.95, 0.16, label, size=6.2, color=INK, font=MONO)
        round_rect(slide, 7.06, row_y + 0.04, 1.68, 0.11, fill=LINE, line=None, radius=0.45)
        round_rect(
            slide,
            7.06,
            row_y + 0.04,
            1.68 * count / max_count,
            0.11,
            fill=ORANGE,
            line=None,
            radius=0.45,
        )
        add_text(slide, 8.80, row_y - 0.01, 0.28, 0.16, str(count), size=6.4, color=ORANGE_DARK, bold=True, font=MONO)

    add_notes(
        slide,
        "Verified on 2026-12-31: make check -> 33 tests OK; casesentry.evaluate -> 35 cases, expected/predicted 23, TP 23, FP 0, FN 0, P/R/F1 1.0 (synthetic fixtures only); "
        "semantic scripted replay -> 10 cases, expected/predicted 10, TP 10, FP 0, FN 0, P/R/F1 1.0, rejected_total 8 with reasons shown (gates only). "
        "Live semantic eval via OpenAI API gpt-5.4 on the same 10 synthetic cases -> 10/10, P/R/F1 1.0, 2 duplicate_finding proposals rejected, no case errors; 17.741 s, 13,471 tokens, estimated $0.044753 at published rates. "
        "gpt-5.4-mini dev runs scored 9/10 (P/R/F1 .90) before and after the target-attribution prompt clarification; gpt-5.4 fixed the two-event target mismatch. Total estimated development spend across smoke + mini dev runs + final run: $0.076139 of the $1.39 API credit. "
        "Synthetic development set only; not official or held-out data. Latest deterministic slice adds onset-before-suspect-product timeline cue and stale label-version check. Remaining: full retrieval, comparable cases, broader timeline/pattern signals, official-data evaluation and safety-DB performance. Inline JS node --check OK.",
    )


def build_next_slide(slide):
    set_title(slide, "Hard constraints & next steps")
    remove_body_placeholder(slide)

    round_rect(slide, 0.39, 1.10, 4.35, 3.88, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 0.53, 1.22, 4.07, 0.14, "CHALLENGES → MITIGATIONS", size=7.0, color=ORANGE, bold=True)
    add_bullets(
        slide,
        0.53,
        1.44,
        4.05,
        2.62,
        [
            ("All-case coverage at DB speed — ", "read-only async/incremental sidecar; no blocking writes; benchmark latency/throughput/availability."),
            ("Evidence fragmentation — ", "reconcile fields, narrative, timelines, source docs, follow-ups, versions, labels, comparable cases."),
            ("Hallucinations & false alarms — ", "exact field/quote/doc/version refs; conf ≥ 0.70; rejection audit; abstain; measure clean FP."),
            ("Human judgment & safety — ", "reviewer accepts/edits/dismisses; no auto-correction or auto-lock; decision support only."),
            ("Still unproven — ", "official-data/held-out accuracy, full doc/version/label/peer coverage, clean-case FP and DB overhead need official data + credentials."),
            ("Out of scope — ", "eDMS/QMS replacement or regulatory submission; build the review layer."),
        ],
        size=7.15,
        color=INK,
        space_after=2.6,
        line_spacing=1.0,
    )
    round_rect(slide, 0.53, 4.12, 4.07, 0.64, fill=ORANGE_SOFT, line=None, radius=0.10)
    add_text(slide, 0.65, 4.19, 3.84, 0.13, "NON-NEGOTIABLE", size=6.2, color=ORANGE, bold=True)
    add_text(
        slide,
        0.65,
        4.36,
        3.84,
        0.34,
        "Every case before lock · traceable evidence + uncertainty · human decides · no DB slowdown.",
        size=7.1,
        color=INK,
        bold=True,
        line_spacing=0.98,
    )

    round_rect(slide, 4.90, 1.10, 4.37, 3.88, fill=LIGHT, line=LINE, radius=0.05)
    add_text(slide, 5.04, 1.22, 4.09, 0.14, "NEXT STEPS · TIMELINE", size=7.0, color=ORANGE, bold=True)
    rect(slide, 5.105, 1.54, 0.018, 3.02, fill=LINE)
    timeline = [
        (
            "NOW → 24 JAN 2027 · EXT. 31 JAN IF REGISTERED BY 24 JAN",
            "Confirm team/mentor; finalize this abstract; obtain official dataset/schema; set up approved LLM access.",
        ),
        (
            "JAN–FEB 2027 · PRE-BUILD",
            "Deepen docs/follow-ups/versions; add comparable cases and label-expectedness, broader timeline/pattern signals; sidecar DB benchmark; live LLM eval.",
        ),
        (
            "15 FEB → 14 MAR 2027 · BUILD SPRINT",
            "Ship all-case pre-lock reviewer UI with traceable evidence + uncertainty; 3 scored attempts; demo video; CI green.",
        ),
        (
            "19–21 MAY 2027 · GRAND FINALE · HYDERABAD (TENTATIVE)",
            "If selected top 9–15: present CaseSentry to Novartis leadership.",
        ),
    ]
    for index, (date_text, description) in enumerate(timeline):
        y = 1.48 + index * 0.84
        add_shape(slide, MSO_SHAPE.OVAL, 5.025, y + 0.04, 0.17, 0.17, fill=ORANGE, line=LIGHT, line_w=1.5)
        add_text(slide, 5.26, y, 3.85, 0.14, date_text, size=6.1, color=ORANGE_DARK, bold=True, line_spacing=0.98)
        add_text(slide, 5.26, y + 0.17, 3.85, 0.52, description, size=7.25, color=INK, line_spacing=1.0)

    add_text(
        slide,
        5.26,
        4.75,
        3.85,
        0.14,
        "Code & checks: github.com/overtough/casesentry",
        size=6.0,
        color=MUTED,
        bold=True,
    )

    add_notes(
        slide,
        "Official PS 01 briefing (23 Dec 2026): today's quality review is post-lock on a ~10% sample; any solution must apply to every case, surface issues while open, "
        "show traceable evidence + uncertainty, keep qualified human judgment as decision-maker, and not reduce safety database speed, availability or response times. "
        "Timeline from NEST 3.0 page accessed 22 Dec 2026: registration closes 24 Jan 2027; extension to 31 Jan for teams registered by 24 Jan; Build sprint 15 Feb–14 Mar 2027; "
        "Grand Finale Hyderabad tentative 19–21 May 2027 (page also lists 19/20 May). Verify dates before submitting. "
        "Team name 'CaseSentry' and leader Anurag Krishna Vennela are draft assumptions; update at registration. Numbers are synthetic/scripted plus a live gpt-5.4 run on 10 synthetic cases only (25 Dec 2026).",
    )


def build_deck(template_path, output_path, team_name, team_leader, ps_number, ps_name):
    prs = Presentation(template_path)
    if len(prs.slides) != 7:
        raise ValueError(f"Expected official template with 7 slides, got {len(prs.slides)}")
    fill_title_slide(prs.slides[0], team_name, team_leader, ps_number, ps_name)
    build_problem_slide(prs.slides[1])
    build_approach_slide(prs.slides[2])
    build_model_slide(prs.slides[3])
    build_results_slide(prs.slides[4])
    build_next_slide(prs.slides[5])
    # Slide 7 is the template's THANK YOU slide; leave untouched.
    prs.core_properties.title = f"NEST 3.0 PS {ps_number} Abstract — {team_name}"
    prs.core_properties.subject = ps_name
    prs.core_properties.author = team_leader
    prs.core_properties.comments = (
        "Aligned to PS 01 briefing (23 Dec 2026) and NEST 3.0 template. "
        "Figures: synthetic/scripted checks (31 Dec 2026) + live gpt-5.4 on 10 synthetic cases (25 Dec 2026); not official-data or safety-DB claims."
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output_path)
    return output_path


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--team-name", default="CaseSentry")
    parser.add_argument("--team-leader", default="Anurag Krishna Vennela")
    parser.add_argument("--ps-number", default="01")
    parser.add_argument("--ps-name", default="Detect hidden quality issues in safety case data")
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.template.exists():
        raise SystemExit(f"Template not found: {args.template}")
    output = build_deck(
        args.template,
        args.output,
        args.team_name,
        args.team_leader,
        args.ps_number,
        args.ps_name,
    )
    check = Presentation(output)
    leftovers = [
        shape.text_frame.text
        for slide in check.slides
        for shape in walk_shapes(slide.shapes)
        if shape.has_text_frame and "[Placeholder]" in shape.text_frame.text
    ]
    if leftovers:
        raise SystemExit(f"Unfilled placeholders remain: {leftovers}")
    print(f"built {output} ({output.stat().st_size} bytes, {len(check.slides)} slides)")


if __name__ == "__main__":
    main()
