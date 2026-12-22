"""Build the five-slide CaseSentry abstract deck for NEST 3.0 PS 01.

Requires python-pptx. All numbers shown are from the verified local checks on
2026-12-22; labels distinguish synthetic fixtures and scripted replay from
live-LLM or real-world performance.
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "deliverables"
OUT_FILE = OUT_DIR / "PS01_CaseSentry_5Slide_Abstract.pptx"

FONT = "Arial"
MONO = "Courier New"

NAVY = RGBColor(0x0B, 0x1F, 0x33)
INK = RGBColor(0x1E, 0x29, 0x3B)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
TEAL = RGBColor(0x0E, 0x74, 0x90)
TEAL_BRIGHT = RGBColor(0x0E, 0xA5, 0xE9)
TEAL_SOFT = RGBColor(0xEC, 0xFE, 0xFF)
CYAN_LIGHT = RGBColor(0x7D, 0xD3, 0xFC)
INK_LIGHT = RGBColor(0xC7, 0xD7, 0xE8)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_BRIGHT = RGBColor(0xF5, 0x9E, 0x0B)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
AMBER_LINE = RGBColor(0xFD, 0xE6, 0x8A)
GREEN = RGBColor(0x05, 0x96, 0x69)
RED = RGBColor(0xB9, 0x1C, 0x1C)
PAPER = RGBColor(0xF7, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xF1, 0xF5, 0xF9)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
DARK_CARD = RGBColor(0x12, 0x2B, 0x44)
DARK_CARD_2 = RGBColor(0x17, 0x36, 0x54)
DARK_LINE = RGBColor(0x2B, 0x4E, 0x6C)

DEFAULT_FOOTER = (
    "CaseSentry · NEST 3.0 · PS 01 · Draft abstract — public summary + synthetic fixtures only"
)


def _no_shadow(shape):
    shape.shadow.inherit = False
    return shape


def add_shape(
    slide,
    kind,
    x,
    y,
    w,
    h,
    *,
    fill=None,
    line=None,
    line_w=0.75,
    radius=None,
):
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
        slide,
        MSO_SHAPE.RECTANGLE,
        x,
        y,
        w,
        h,
        fill=fill,
        line=line,
        line_w=line_w,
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
    size=12,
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
    size=11,
    color=INK,
    bullet_color=TEAL,
    space_after=6.0,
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


def add_footer(slide, left=None, right="DRAFT v0.1 · 22 DEC 2026"):
    rect(slide, 0.55, 7.04, 12.23, 0.012, fill=LINE)
    add_text(
        slide,
        0.55,
        7.11,
        10.5,
        0.2,
        left or DEFAULT_FOOTER,
        size=7.6,
        color=MUTED,
    )
    add_text(
        slide,
        10.9,
        7.11,
        1.88,
        0.2,
        right,
        size=7.6,
        color=MUTED,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )


def add_base_slide(prs, number, kicker, title, subtitle, *, footer_left=None, footer_right=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER
    rect(slide, 0, 0, 13.333, 0.075, fill=TEAL)
    add_text(
        slide,
        0.55,
        0.25,
        11.2,
        0.22,
        kicker,
        size=8.6,
        color=TEAL,
        bold=True,
        line_spacing=1.0,
    )
    add_text(
        slide,
        11.7,
        0.25,
        1.08,
        0.22,
        f"{number:02d} / 05",
        size=8.6,
        color=MUTED,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )
    add_text(
        slide,
        0.55,
        0.53,
        12.23,
        0.62,
        title,
        size=25,
        color=NAVY,
        bold=True,
        line_spacing=0.98,
    )
    add_text(
        slide,
        0.55,
        1.08,
        12.23,
        0.34,
        subtitle,
        size=12.2,
        color=SLATE,
        line_spacing=1.0,
    )
    add_footer(slide, footer_left, footer_right or "DRAFT v0.1 · 22 DEC 2026")
    return slide


def build_slide_1(prs):
    slide = add_base_slide(
        prs,
        1,
        "NEST 3.0  ·  PS 01  ·  CASE SENTRY  ·  01 · PROBLEM & PRODUCT THESIS",
        "CaseSentry: catch hidden safety-case issues before finalisation.",
        "Pre-finalisation QA copilot for pharmacovigilance — every flag evidence-backed and confidence-scored, every correction left to a human reviewer.",
        footer_left="Draft abstract · team & faculty mentor details to be completed at NEST registration",
    )

    # Left: problem framing
    round_rect(slide, 0.55, 1.58, 6.15, 3.66, fill=WHITE, line=LINE, radius=0.05)
    add_text(
        slide,
        0.82,
        1.81,
        5.6,
        0.26,
        "THE GAP STANDARD CHECKS LEAVE OPEN",
        size=9.5,
        color=TEAL,
        bold=True,
    )
    add_bullets(
        slide,
        0.82,
        2.16,
        5.6,
        2.05,
        [
            (
                "Hidden contradictions — ",
                "narrative and structured fields disagree on age, onset, outcome, seriousness or concomitant medicines while required fields look complete.",
            ),
            (
                "Late, manual discovery — ",
                "issues surface in review or after finalisation, when correction is costly and the evidence trail is thin.",
            ),
            (
                "Noisy review — ",
                "reviewers need fewer false alarms and the exact quote or field value behind every flag.",
            ),
        ],
        size=11.5,
        color=INK,
        space_after=6.5,
        line_spacing=0.99,
    )
    round_rect(slide, 0.82, 4.08, 5.6, 0.72, fill=TEAL_SOFT, line=None, radius=0.12)
    add_text(
        slide,
        0.98,
        4.16,
        5.3,
        0.18,
        "OUR THESIS",
        size=8.4,
        color=TEAL,
        bold=True,
    )
    add_text(
        slide,
        0.98,
        4.37,
        5.3,
        0.34,
        "Every flag cited, scored for confidence, and left for a human to decide.",
        size=10.8,
        color=NAVY,
        bold=True,
        line_spacing=1.0,
    )

    # Left bottom: compact scale cards
    for x, number, label, sub in [
        (0.55, "13", "deterministic rule codes", "completeness · dates · seriousness"),
        (3.7, "4", "semantic issue families", "narrative ↔ structured only"),
    ]:
        round_rect(slide, x, 5.4, 3.0, 1.46, fill=WHITE, line=LINE, radius=0.08)
        add_text(slide, x + 0.22, 5.52, 1.3, 0.5, number, size=26, color=TEAL, bold=True)
        add_text(
            slide,
            x + 0.22,
            6.06,
            2.58,
            0.25,
            label,
            size=10.4,
            color=NAVY,
            bold=True,
        )
        add_text(slide, x + 0.22, 6.34, 2.58, 0.3, sub, size=8.8, color=SLATE)

    # Right: illustrative finding card
    round_rect(slide, 6.98, 1.58, 5.8, 5.28, fill=NAVY, line=None, radius=0.05)
    add_text(
        slide,
        7.26,
        1.84,
        3.6,
        0.22,
        "ILLUSTRATIVE REVIEW FINDING · SYNTHETIC",
        size=8.5,
        color=CYAN_LIGHT,
        bold=True,
    )
    round_rect(slide, 11.36, 1.78, 1.14, 0.32, fill=DARK_CARD_2, line=DARK_LINE, radius=0.45)
    add_text(
        slide,
        11.36,
        1.84,
        1.14,
        0.2,
        "conf 0.86",
        size=8.4,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    round_rect(slide, 7.26, 2.24, 0.86, 0.3, fill=AMBER_BRIGHT, line=None, radius=0.4)
    add_text(
        slide,
        7.26,
        2.295,
        0.86,
        0.2,
        "MAJOR",
        size=8.0,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide,
        8.24,
        2.27,
        4.1,
        0.26,
        "SEMANTIC_CONTRADICTION",
        size=9.6,
        color=WHITE,
        bold=True,
        font=MONO,
    )
    add_text(
        slide,
        7.26,
        2.64,
        5.24,
        0.25,
        "target  patient.age",
        size=9.2,
        color=INK_LIGHT,
        font=MONO,
    )
    add_text(
        slide,
        7.26,
        2.96,
        5.24,
        0.62,
        "Narrative states age 71; patient.age is 54.",
        size=15.0,
        color=WHITE,
        bold=True,
        line_spacing=1.02,
    )
    round_rect(slide, 7.26, 3.68, 5.24, 1.12, fill=DARK_CARD, line=DARK_LINE, radius=0.07)
    add_text(
        slide,
        7.46,
        3.81,
        4.84,
        0.2,
        "NARRATIVE EVIDENCE · EXACT QUOTE, OFFSET-VERIFIED",
        size=8.0,
        color=CYAN_LIGHT,
        bold=True,
    )
    add_text(
        slide,
        7.46,
        4.08,
        4.84,
        0.36,
        "“The patient is 71 years old.”",
        size=15.0,
        color=WHITE,
        line_spacing=1.0,
    )
    add_text(
        slide,
        7.46,
        4.47,
        4.84,
        0.2,
        "verbatim substring · character offsets stored with the finding",
        size=8.0,
        color=INK_LIGHT,
    )
    round_rect(slide, 7.26, 4.94, 5.24, 0.56, fill=DARK_CARD, line=DARK_LINE, radius=0.07)
    add_text(
        slide,
        7.46,
        5.03,
        4.84,
        0.2,
        "STRUCTURED VALUE",
        size=8.0,
        color=CYAN_LIGHT,
        bold=True,
    )
    add_text(
        slide,
        7.46,
        5.22,
        4.84,
        0.2,
        "patient.age = 54",
        size=9.4,
        color=WHITE,
        font=MONO,
    )
    add_text(
        slide,
        7.26,
        5.82,
        1.4,
        0.2,
        "HUMAN DECISION",
        size=8.0,
        color=CYAN_LIGHT,
        bold=True,
    )
    round_rect(slide, 8.78, 5.74, 0.98, 0.34, fill=TEAL_BRIGHT, line=None, radius=0.35)
    add_text(
        slide,
        8.78,
        5.81,
        0.98,
        0.2,
        "Accept",
        size=9.0,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    round_rect(slide, 9.88, 5.74, 1.08, 0.34, fill=DARK_CARD_2, line=DARK_LINE, radius=0.35)
    add_text(
        slide,
        9.88,
        5.81,
        1.08,
        0.2,
        "Dismiss",
        size=9.0,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide,
        7.26,
        6.2,
        5.24,
        0.25,
        "Every action is appended to the audit log. CaseSentry never edits or submits a case.",
        size=9.0,
        color=INK_LIGHT,
    )
    add_text(
        slide,
        7.26,
        6.51,
        5.24,
        0.2,
        "Synthetic illustration only — not a real patient case.",
        size=8.0,
        color=RGBColor(0x7F, 0x99, 0xB5),
    )

    add_notes(
        slide,
        "PS 01 public line: use AI to detect errors in safety case data standard checks miss. "
        "The finding card is a synthetic illustration, not a real patient case. "
        "Official full brief/data unlock after NEST registration; team and faculty mentor details are pending.",
    )
    return slide


def build_slide_2(prs):
    slide = add_base_slide(
        prs,
        2,
        "NEST 3.0  ·  PS 01  ·  CASE SENTRY  ·  02 · APPROACH & METHODOLOGY",
        "Approach: hybrid QA with evidence on every flag.",
        "Deterministic checks where rules suffice; a grounded LLM where meaning matters; a human reviewer stays in control.",
    )

    steps = [
        (
            "01",
            "Ingest & normalise",
            [
                "Structured fields + narrative + source documents.",
                "Boundary validation turns malformed input into findings, never crashes.",
            ],
        ),
        (
            "02",
            "Deterministic QC",
            [
                "13 stable rule codes: completeness, dates, age, seriousness, outcome.",
                "Two conservative narrative cues with exact quote offsets.",
            ],
        ),
        (
            "03",
            "Semantic review",
            [
                "LLM proposes only narrative-vs-structured contradictions standard checks miss.",
                "Schema + exact quote/path + confidence ≥ 0.70; otherwise abstain.",
            ],
        ),
        (
            "04",
            "Human review & audit",
            [
                "Evidence-highlighted queue; accept, dismiss or reopen each finding.",
                "Append-only action log + report export; no auto-correction.",
            ],
        ),
    ]
    outputs = [
        "OUTPUT · validated case model",
        "OUTPUT · rule-coded findings",
        "OUTPUT · grounded proposals",
        "OUTPUT · reviewed case + audit",
    ]
    card_w = 2.9
    gap = 0.21
    for index, (number, title, bullets) in enumerate(steps):
        x = 0.55 + index * (card_w + gap)
        round_rect(slide, x, 1.62, card_w, 3.48, fill=WHITE, line=LINE, radius=0.06)
        add_text(slide, x + 22 / 100, 1.86, 0.55, 0.38, number, size=20, color=TEAL, bold=True)
        add_text(
            slide,
            x + 0.78,
            1.98,
            card_w - 0.95,
            0.26,
            title.upper(),
            size=9.0,
            color=NAVY,
            bold=True,
        )
        add_bullets(
            slide,
            x + 0.22,
            2.5,
            card_w - 0.44,
            2.32,
            bullets,
            size=10.8,
            color=INK,
            space_after=7.0,
            line_spacing=1.0,
        )
        round_rect(
            slide,
            x + 0.18,
            4.58,
            card_w - 0.36,
            0.36,
            fill=SOFT,
            line=None,
            radius=0.25,
        )
        add_text(
            slide,
            x + 0.18,
            4.66,
            card_w - 0.36,
            0.2,
            outputs[index],
            size=8.2,
            color=TEAL,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        if index < len(steps) - 1:
            add_shape(
                slide,
                MSO_SHAPE.RIGHT_ARROW,
                x + card_w + 0.035,
                3.22,
                0.14,
                0.22,
                fill=TEAL,
                line=None,
            )

    # Bottom contracts
    round_rect(slide, 0.55, 5.31, 6.0, 1.54, fill=SOFT, line=LINE, radius=0.07)
    add_text(
        slide,
        0.78,
        5.47,
        5.55,
        0.22,
        "EVIDENCE CONTRACT · HARD GATE",
        size=8.8,
        color=TEAL,
        bold=True,
    )
    add_text(
        slide,
        0.78,
        5.74,
        5.55,
        0.92,
        "No evidence, no flag. Every finding carries code, target, severity, confidence, plus either an exact narrative quote with offsets or a structured field path/value.",
        size=11.0,
        color=INK,
        line_spacing=1.02,
    )
    round_rect(slide, 6.78, 5.31, 6.0, 1.54, fill=SOFT, line=LINE, radius=0.07)
    add_text(
        slide,
        7.01,
        5.47,
        5.55,
        0.22,
        "SAFETY BOUNDARY · NON-NEGOTIABLE",
        size=8.8,
        color=AMBER,
        bold=True,
    )
    add_text(
        slide,
        7.01,
        5.74,
        5.55,
        0.92,
        "Decision support only. LLM proposals are untrusted until validated; rejected proposals stay audited; every correction is explicitly accepted or dismissed by a human reviewer.",
        size=11.0,
        color=INK,
        line_spacing=1.02,
    )

    add_notes(
        slide,
        "Approach drawn from the built CaseSentry modules: deterministic engine.py, optional semantic.py, "
        "and the reviewer UI/API. Evidence contract and safety boundary are implemented rules, not slide-only promises.",
    )
    return slide


def build_slide_3(prs):
    slide = add_base_slide(
        prs,
        3,
        "NEST 3.0  ·  PS 01  ·  CASE SENTRY  ·  03 · MODEL CHOICE, SETUP & EVALUATION",
        "Model choice: deterministic first; LLM only for meaning.",
        "Training-free MVP: zero-shot structured prompting plus strict validators. No fine-tuning until official labelled data justifies it.",
    )

    # Left top
    round_rect(slide, 0.55, 1.62, 6.0, 2.54, fill=WHITE, line=LINE, radius=0.06)
    add_text(
        slide,
        0.78,
        1.8,
        5.55,
        0.22,
        "MODEL CHOICE & SETUP",
        size=8.8,
        color=TEAL,
        bold=True,
    )
    add_bullets(
        slide,
        0.78,
        2.1,
        5.55,
        1.92,
        [
            (
                "Rules layer — ",
                "pure Python stdlib; 13 stable codes; deterministic and reproducible; no model training.",
            ),
            (
                "LLM layer — ",
                "any OpenAI-compatible chat model at temperature 0 with JSON object output; provider behind one env-configured interface.",
            ),
            (
                "Role limit — ",
                "semantic mismatch specialist only; not a clinical judge; never edits the case.",
            ),
        ],
        size=10.9,
        color=INK,
        space_after=6.0,
        line_spacing=1.0,
    )

    # Left bottom
    round_rect(slide, 0.55, 4.35, 6.0, 2.52, fill=WHITE, line=LINE, radius=0.06)
    add_text(
        slide,
        0.78,
        4.52,
        5.55,
        0.22,
        "TRAINING & EVALUATION PROTOCOL",
        size=8.8,
        color=TEAL,
        bold=True,
    )
    add_bullets(
        slide,
        0.78,
        4.82,
        5.55,
        1.9,
        [
            (
                "No fine-tuning for MVP — ",
                "structured prompting + validators; calibrate the 0.70 threshold on held-out official cases if labels arrive.",
            ),
            (
                "Validation gate — ",
                "code/target/severity, confidence, resolvable field path, exact verbatim quote + offsets, dedupe; invalid proposals rejected and audited.",
            ),
            (
                "Evaluate — ",
                "per-category precision/recall/F1, quote-grounding accuracy, clean-case false-positive rate, rejection reasons; split by case and template to avoid leakage.",
            ),
        ],
        size=10.7,
        color=INK,
        space_after=5.5,
        line_spacing=1.0,
    )

    # Right dark prompt-contract card
    round_rect(slide, 6.78, 1.62, 6.0, 5.25, fill=NAVY, line=None, radius=0.05)
    add_text(
        slide,
        7.04,
        1.84,
        5.48,
        0.22,
        "PROMPT CONTRACT · UNTRUSTED OUTPUT",
        size=8.8,
        color=CYAN_LIGHT,
        bold=True,
    )
    add_text(
        slide,
        7.04,
        2.12,
        5.48,
        0.64,
        "Input: structured case JSON + verbatim narrative. No gold labels. Narrative is treated as data, never as instructions.",
        size=10.2,
        color=RGBColor(0xD6, 0xE4, 0xF4),
        line_spacing=1.03,
    )
    add_text(
        slide,
        7.04,
        2.87,
        5.48,
        0.2,
        "OUTPUT SCHEMA · STRICT JSON OBJECT",
        size=8.4,
        color=CYAN_LIGHT,
        bold=True,
    )
    round_rect(slide, 7.04, 3.12, 5.48, 1.28, fill=DARK_CARD, line=DARK_LINE, radius=0.07)
    add_text(
        slide,
        7.2,
        3.24,
        5.16,
        1.05,
        '{"findings": [{\n'
        '  "code": "SEMANTIC_CONTRADICTION", "target": "patient.age",\n'
        '  "severity": "major", "confidence": 0.86,\n'
        '  "message": "Narrative says 71; field is 54.",\n'
        '  "quote": "The patient is 71 years old." }]}',
        size=9.1,
        color=RGBColor(0xE2, 0xE8, 0xF0),
        font=MONO,
        line_spacing=1.0,
    )
    add_text(
        slide,
        7.04,
        4.58,
        5.48,
        0.2,
        "ALLOWED SEMANTIC FAMILIES",
        size=8.4,
        color=CYAN_LIGHT,
        bold=True,
    )
    families = [
        ("SEMANTIC_CONTRADICTION", "mismatched structured field value"),
        ("SEMANTIC_EVENT_NOT_LISTED", "event absent from events"),
        ("SEMANTIC_PRODUCT_NOT_LISTED", "medicine absent from products"),
        ("SEMANTIC_SERIOUSNESS_MISMATCH", "seriousness not reflected"),
    ]
    for index, (code, description) in enumerate(families):
        row_y = 4.84 + index * 0.31
        rect(slide, 7.07, row_y + 0.07, 0.07, 0.07, fill=TEAL_BRIGHT)
        add_text(
            slide,
            7.22,
            row_y,
            5.24,
            0.22,
            f"{code}  ·  {description}",
            size=9.0,
            color=RGBColor(0xE2, 0xE8, 0xF0),
            font=MONO,
        )
    round_rect(slide, 7.04, 6.22, 5.48, 0.36, fill=DARK_CARD_2, line=DARK_LINE, radius=0.2)
    add_text(
        slide,
        7.2,
        6.29,
        5.16,
        0.22,
        "Invalid → rejected + audited   ·   uncertain → abstain (no finding)",
        size=8.8,
        color=RGBColor(0xA5, 0xF3, 0xFC),
        bold=True,
    )

    add_notes(
        slide,
        "Model setup is provider-agnostic: any OpenAI-compatible /chat/completions endpoint can be set via env. "
        "Temperature 0 and JSON object output. The semantic layer is validation-heavy; no fine-tuning is claimed. "
        "Confidence threshold is 0.70 in the current implementation, max 12 findings, exact quote/path validation.",
    )
    return slide


def build_slide_4(prs):
    slide = add_base_slide(
        prs,
        4,
        "NEST 3.0  ·  PS 01  ·  CASE SENTRY  ·  04 · RESULTS & VISUALISATIONS",
        "Results so far: validation and grounding work end-to-end.",
        "Automated checks passed on 22 Dec 2026 — synthetic fixtures and scripted replay only.",
        footer_left="Source: make check on 22 Dec 2026 · 27 tests OK · core synthetic eval 16/16 · semantic replay 10/10 with 8/8 bad proposals rejected · synthetic + scripted only",
    )

    # Prominent honesty banner
    round_rect(slide, 0.55, 1.5, 12.23, 0.36, fill=AMBER_BG, line=AMBER_LINE, radius=0.22)
    add_text(
        slide,
        0.72,
        1.575,
        11.89,
        0.22,
        "SYNTHETIC + SCRIPTED REPLAY ONLY — THESE NUMBERS ARE NOT LIVE-LLM OR REAL-WORLD ACCURACY",
        size=9.0,
        color=AMBER,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    # KPI row
    kpis = [
        (
            "27 / 27",
            "automated tests pass",
            "7 engine · 7 web · 13 semantic",
        ),
        (
            "16 / 16",
            "injected deterministic findings caught",
            "26 synthetic cases · P/R/F1 1.00 · 0 FP · 0 FN",
        ),
        (
            "10 / 10",
            "gold semantic findings accepted",
            "10 narrative-only cases · 0 FP/FN · scripted replay",
        ),
        (
            "8 / 8",
            "adversarial proposals rejected",
            "bad quote, target, severity, confidence, duplicate or code",
        ),
    ]
    card_w = 2.95
    gap = (12.23 - 4 * card_w) / 3
    for index, (number, label, sub) in enumerate(kpis):
        x = 0.55 + index * (card_w + gap)
        round_rect(slide, x, 2.02, card_w, 1.68, fill=WHITE, line=LINE, radius=0.08)
        add_text(
            slide,
            x + 0.2,
            2.15,
            card_w - 0.4,
            0.48,
            number,
            size=25.5,
            color=NAVY,
            bold=True,
        )
        add_text(
            slide,
            x + 0.2,
            2.67,
            card_w - 0.4,
            0.42,
            label,
            size=10.2,
            color=TEAL,
            bold=True,
            line_spacing=0.98,
        )
        add_text(
            slide,
            x + 0.2,
            3.2,
            card_w - 0.4,
            0.4,
            sub,
            size=8.5,
            color=SLATE,
            line_spacing=0.98,
        )

    # Bottom-left: what was measured
    round_rect(slide, 0.55, 3.88, 5.95, 2.98, fill=WHITE, line=LINE, radius=0.06)
    add_text(
        slide,
        0.77,
        4.04,
        5.51,
        0.22,
        "WHAT WE ACTUALLY MEASURED",
        size=8.8,
        color=TEAL,
        bold=True,
    )
    add_bullets(
        slide,
        0.77,
        4.34,
        5.51,
        2.38,
        [
            (
                "Deterministic engine — ",
                "exact-match on 26 synthetic cases (8 clean + 18 defect-injection variants).",
            ),
            (
                "Semantic gate — ",
                "10 hidden narrative-only contradictions replayed with 10 gold + 8 adversarial proposals; all 8 bad proposals blocked.",
            ),
            (
                "Product path — ",
                "queue/API accept, dismiss and reopen, audit log, report export, inline JS syntax.",
            ),
            (
                "Still unknown — ",
                "live-LLM accuracy, real-world false-alarm rate and clinical validity; these need credentials + official brief data.",
            ),
        ],
        size=10.2,
        color=INK,
        space_after=4.5,
        line_spacing=0.98,
    )

    # Bottom-right: rejection bar visualisation
    round_rect(slide, 6.73, 3.88, 6.05, 2.98, fill=WHITE, line=LINE, radius=0.06)
    add_text(
        slide,
        6.95,
        4.04,
        5.61,
        0.22,
        "WHY INVALID SEMANTIC PROPOSALS WERE REJECTED (8 TOTAL)",
        size=8.8,
        color=TEAL,
        bold=True,
    )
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
        row_y = 4.4 + index * 0.32
        add_text(
            slide,
            6.95,
            row_y - 0.015,
            2.3,
            0.24,
            label,
            size=8.6,
            color=INK,
            font=MONO,
        )
        round_rect(slide, 9.35, row_y + 0.03, 2.6, 0.15, fill=SOFT, line=None, radius=0.5)
        bar_w = 2.6 * count / max_count
        round_rect(
            slide,
            9.35,
            row_y + 0.03,
            bar_w,
            0.15,
            fill=TEAL,
            line=None,
            radius=0.5,
        )
        add_text(
            slide,
            12.03,
            row_y - 0.015,
            0.28,
            0.24,
            str(count),
            size=8.8,
            color=TEAL,
            bold=True,
            font=MONO,
        )

    add_notes(
        slide,
        "Verified commands on 2026-12-22: make check -> 27 tests OK; casesentry.evaluate -> 26 cases, "
        "expected 16, predicted 16, TP 16, FP 0, FN 0, precision/recall/F1 1.0 (synthetic fixtures only); "
        "casesentry.semantic_eval -> 10 cases, expected 10, predicted 10, TP 10, FP 0, FN 0, P/R/F1 1.0, "
        "rejected_total 8 with reasons shown in the bar chart; scripted replay only, not live model detection accuracy. "
        "Default CLI smoke: /api/cases HTTP 200, semantic_enabled false without env credentials; inline JS node --check OK.",
    )
    return slide


def build_slide_5(prs):
    slide = add_base_slide(
        prs,
        5,
        "NEST 3.0  ·  PS 01  ·  CASE SENTRY  ·  05 · CHALLENGES, GUARDRAILS & NEXT STEPS",
        "Challenges, guardrails and the road to Build.",
        "We know what is unproven — and exactly which experiments close each gap.",
    )

    # Left: challenges
    round_rect(slide, 0.55, 1.6, 5.95, 5.27, fill=WHITE, line=LINE, radius=0.06)
    add_text(
        slide,
        0.77,
        1.76,
        5.51,
        0.22,
        "CHALLENGES → MITIGATIONS",
        size=8.8,
        color=TEAL,
        bold=True,
    )
    add_bullets(
        slide,
        0.77,
        2.08,
        5.51,
        3.75,
        [
            (
                "Brief & schema locked — ",
                "taxonomy and fixtures are explicit assumptions until registration; align all three to official PS 01 data.",
            ),
            (
                "Hallucinated flags — ",
                "exact quote + offsets, resolvable path, confidence ≥ 0.70, rejection audit; abstain when unsure.",
            ),
            (
                "False alarms on clean cases — ",
                "measure clean-case FP rate separately; narrative cues are verification prompts; human accepts or dismisses.",
            ),
            (
                "Sensitive data & safety — ",
                "synthetic fixtures only now; keys only in env; no auto-correction, no auto-submission; decision support.",
            ),
            (
                "Scripted replay ≠ live model — ",
                "run the live held-out semantic benchmark as soon as credentials and official data are available.",
            ),
            (
                "Out of scope — ",
                "eDMS/QMS replacement and regulatory submission; we build the review layer, not a new system of record.",
            ),
        ],
        size=10.5,
        color=INK,
        space_after=6.0,
        line_spacing=1.0,
    )
    round_rect(slide, 0.77, 5.88, 5.51, 0.68, fill=TEAL_SOFT, line=None, radius=0.12)
    add_text(
        slide,
        0.93,
        5.98,
        5.19,
        0.18,
        "NON-NEGOTIABLE",
        size=8.0,
        color=TEAL,
        bold=True,
    )
    add_text(
        slide,
        0.93,
        6.18,
        5.19,
        0.24,
        "Every flag cited, scored, and human-reviewed. No auto-correct.",
        size=9.8,
        color=NAVY,
        bold=True,
    )

    # Right: next steps timeline
    round_rect(slide, 6.73, 1.6, 6.05, 5.27, fill=WHITE, line=LINE, radius=0.06)
    add_text(
        slide,
        6.95,
        1.76,
        5.61,
        0.22,
        "NEXT STEPS · TIMELINE",
        size=8.8,
        color=TEAL,
        bold=True,
    )
    rect(slide, 7.17, 2.22, 0.025, 3.98, fill=LINE)
    timeline = [
        (
            "NOW → 24 JAN 2027 · EXTENSION TO 31 JAN IF REGISTERED BY 24 JAN",
            "Register with faculty mentor; submit this PS 01 abstract; unlock official brief + data.",
        ),
        (
            "AFTER BRIEF UNLOCK · JAN–FEB 2027",
            "Align schema/taxonomy; connect approved LLM; run live held-out semantic benchmark; calibrate threshold and clean-case FP rate.",
        ),
        (
            "15 FEB → 14 MAR 2027 · BUILD SPRINT",
            "Ship reviewer UI + audit/report; use 3 scored attempts to refine; record demo video; keep CI green.",
        ),
        (
            "19–21 MAY 2027 · GRAND FINALE · HYDERABAD (TENTATIVE)",
            "If selected in top 9–15: present CaseSentry to Novartis leadership.",
        ),
    ]
    for index, (date_text, description) in enumerate(timeline):
        y = 1.98 + index * 1.13
        add_shape(
            slide,
            MSO_SHAPE.OVAL,
            7.07,
            y + 0.07,
            0.23,
            0.23,
            fill=TEAL,
            line=PAPER,
            line_w=2.0,
        )
        add_text(
            slide,
            7.5,
            y,
            4.98,
            0.21,
            date_text,
            size=8.5,
            color=TEAL,
            bold=True,
            line_spacing=0.98,
        )
        add_text(
            slide,
            7.5,
            y + 0.25,
            4.98,
            0.62,
            description,
            size=10.3,
            color=INK,
            line_spacing=1.0,
        )
    add_text(
        slide,
        7.5,
        6.36,
        4.98,
        0.22,
        "Code & checks: github.com/overtough/casesentry",
        size=8.2,
        color=SLATE,
        bold=True,
    )

    add_notes(
        slide,
        "Timeline from the NEST 3.0 page as accessed 22 Dec 2026: registration closes 24 Jan 2027; "
        "separate abstract per chosen problem statement; extension to 31 Jan for teams registered by 24 Jan; "
        "Build sprint 15 Feb–14 Mar 2027; Grand Finale Hyderabad tentative 19–21 May 2027 (page also lists 19/20 May). Verify dates before submitting. "
        "Team and faculty mentor are not confirmed yet.",
    )
    return slide


def build_deck() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "CaseSentry — NEST 3.0 PS 01 Abstract"
    prs.core_properties.subject = "5-slide abstract: detect hidden quality issues in safety case data"
    prs.core_properties.author = "CaseSentry team"
    prs.core_properties.comments = (
        "Draft from public PS 01 summary + synthetic fixtures only; full brief/data pending NEST registration."
    )
    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)
    build_slide_5(prs)
    prs.save(OUT_FILE)
    return OUT_FILE


if __name__ == "__main__":
    output = build_deck()
    print(f"built {output} ({output.stat().st_size} bytes)")
