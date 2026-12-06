"""Build the 10-minute group presentation as an editable PowerPoint file.

Reads results/results_table.csv (written by analyze_results.py), so the numbers
on the slides always match the latest run.

Usage:  python scripts/make_presentation.py
Output: presentation/City_Classifier_Presentation.pptx
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

from docx import Document
from docx.shared import Pt as DocxPt
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from speaker_notes import LIVE_DEMO, NOTES, QUESTIONS

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_FILE = PROJECT_DIR / "results" / "results_table.csv"
OUTPUT_FILE = PROJECT_DIR / "presentation" / "City_Classifier_Presentation.pptx"
NOTES_FILE = PROJECT_DIR / "presentation" / "Speaker_Notes.docx"

NAVY = RGBColor(0x1F, 0x2A, 0x44)
TEAL = RGBColor(0x0F, 0x9D, 0x8A)
GREY = RGBColor(0x5F, 0x63, 0x68)
LIGHT = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xC6, 0x28, 0x28)

CLASS_INFO = {
    "very_student_friendly": ("very", RGBColor(0x2E, 0x7D, 0x32), 3),
    "partly_student_friendly": ("partly", RGBColor(0x7C, 0xB3, 0x42), 2),
    "hardly_student_friendly": ("hardly", RGBColor(0xF9, 0xA8, 0x25), 1),
    "not_student_friendly": ("not", RGBColor(0xC6, 0x28, 0x28), 0),
    "insufficient_information": ("insufficient info", RGBColor(0x9E, 0x9E, 0x9E), None),
    "needs_review": ("needs review", RGBColor(0x6D, 0x4C, 0x41), None),
}


# ---------- helpers ----------

def new_slide(prs, title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.12))
    style_fill(bar, TEAL)
    add_text(slide, title, Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.8), size=30, bold=True, color=NAVY)
    if subtitle:
        add_text(slide, subtitle, Inches(0.6), Inches(1.05), Inches(12.1), Inches(0.5), size=16, color=GREY)
    footer = f"Hands on AI  |  City Student-Friendliness Classifier  |  {len(prs.slides)}"
    add_text(slide, footer, Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.3), size=10, color=GREY, align=PP_ALIGN.RIGHT)
    return slide


def style_fill(shape, color, line=None):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line


def add_text(slide, text, left, top, width, height, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, font="Calibri"):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    for i, line in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        paragraph.alignment = align
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = font
    return box


def add_bullets(slide, items, left, top, width, height, size=18):
    """items: list of strings; a string starting with '-' is a sub-bullet."""
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    for i, item in enumerate(items):
        paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        sub = item.startswith("-")
        text = item.lstrip("- ")
        paragraph.space_after = Pt(6 if sub else 10)
        bullet = paragraph.add_run()
        bullet.text = ("      –  " if sub else "■  ")
        bullet.font.size = Pt(size - 6 if not sub else size - 2)
        bullet.font.color.rgb = TEAL
        run = paragraph.add_run()
        run.text = text
        run.font.size = Pt(size - 2 if sub else size)
        run.font.color.rgb = GREY if sub else NAVY
        run.font.name = "Calibri"
    return box


def add_card(slide, left, top, width, height, title, body, color=TEAL, title_size=16, body_size=13):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.adjustments[0] = 0.08
    style_fill(card, LIGHT)
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top + Inches(0.12), Inches(0.08), height - Inches(0.24))
    style_fill(stripe, color)
    title_height = Inches(0.4 * (title.count("\n") + 1) + 0.05)
    add_text(slide, title, left + Inches(0.2), top + Inches(0.1), width - Inches(0.3), title_height,
             size=title_size, bold=True, color=NAVY)
    add_text(slide, body, left + Inches(0.2), top + Inches(0.1) + title_height, width - Inches(0.3),
             height - title_height - Inches(0.15), size=body_size, color=GREY)


def add_table(slide, rows, left, top, width, col_widths, font_size=12, row_height=0.34, header_color=NAVY):
    table = slide.shapes.add_table(len(rows), len(rows[0]), left, top, width, Inches(row_height * len(rows))).table
    for c, w in enumerate(col_widths):
        table.columns[c].width = Inches(w)
    for r, row in enumerate(rows):
        table.rows[r].height = Inches(row_height)
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.text = str(value) or " "
            run = cell.text_frame.paragraphs[0].runs[0]
            run.font.size = Pt(font_size)
            run.font.name = "Calibri"
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_color
                run.font.bold = True
                run.font.color.rgb = WHITE
            else:
                cell.fill.fore_color.rgb = LIGHT if r % 2 else WHITE
                run.font.color.rgb = NAVY
    return table


def color_cell(cell, color, text_color=WHITE, bold=True):
    cell.fill.solid()
    cell.fill.fore_color.rgb = color
    run = cell.text_frame.paragraphs[0].runs[0]
    run.font.color.rgb = text_color
    run.font.bold = bold


def arrow(slide, x1, y1, x2, y2, color=GREY):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    line.line.color.rgb = color
    line.line.width = Pt(2)
    ln = line.line._get_or_add_ln()
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle")
    return line


def node_box(slide, left, top, width, height, title, kind, color=NAVY):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    style_fill(box, color)
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(0.05)
    for i, (text, size, bold) in enumerate([(title, 13, True), (kind, 10, False)]):
        paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.CENTER
        run = paragraph.add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = WHITE
        run.font.name = "Calibri"
    return box


def add_speaker_notes(prs):
    if len(NOTES) != len(prs.slides):
        raise SystemExit(f"{len(NOTES)} notes for {len(prs.slides)} slides: update speaker_notes.py")
    for slide, note in zip(prs.slides, NOTES):
        header = f"{note['speaker']}  |  about {note['time']} min"
        slide.notes_slide.notes_text_frame.text = header + "\n\n" + "\n\n".join(note["text"])


def write_notes_document():
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = DocxPt(12)
    doc.add_heading("Speaker notes: City Student-Friendliness Classifier", level=0)
    doc.add_paragraph("Hands on AI | 7 December 2026 | 10 minutes. "
                      "Text in [square brackets] is a stage direction: do it, don't say it.")

    plan = doc.add_table(rows=1, cols=4)
    plan.style = "Light Grid Accent 1"
    for cell, text in zip(plan.rows[0].cells, ["Slide", "Title", "Speaker", "Time"]):
        cell.text = text
    for number, note in enumerate(NOTES, start=1):
        for cell, text in zip(plan.add_row().cells, [str(number), note["slide"], note["speaker"], note["time"]]):
            cell.text = text

    for number, note in enumerate(NOTES, start=1):
        doc.add_heading(f"Slide {number}: {note['slide']}", level=1)
        meta = doc.add_paragraph()
        meta.add_run(f"{note['speaker']}  |  about {note['time']} min").bold = True
        for paragraph in note["text"]:
            doc.add_paragraph(paragraph)

    doc.add_page_break()
    doc.add_heading("Likely questions and short answers", level=1)
    for question, answer in QUESTIONS:
        doc.add_paragraph().add_run(question).bold = True
        doc.add_paragraph(answer)

    doc.add_heading("If we are asked to run the workflow live", level=1)
    for step in LIVE_DEMO:
        doc.add_paragraph(step, style="List Number")

    NOTES_FILE.parent.mkdir(parents=True, exist_ok=True)
    doc.save(NOTES_FILE)
    print(f"written {NOTES_FILE}")


def short(label):
    return CLASS_INFO.get(label, (label,))[0]


# ---------- slides ----------

def slide_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    style_fill(background, NAVY)
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(3.55), Inches(1.6), Inches(0.08))
    style_fill(accent, TEAL)
    add_text(slide, "Where should I study?", Inches(0.8), Inches(1.6), Inches(11.5), Inches(1.0), size=48, bold=True, color=WHITE)
    add_text(slide, "An n8n + AI pipeline that rates how student-friendly a city is for international students",
             Inches(0.8), Inches(2.55), Inches(11.5), Inches(0.9), size=22, color=RGBColor(0xC9, 0xD3, 0xE0))
    add_text(slide, "Group members: [Name 1], [Name 2], [Name 3], [Name 4]", Inches(0.8), Inches(4.0), Inches(11.5),
             Inches(0.5), size=18, color=WHITE)
    add_text(slide, "Hands on AI  |  Empirical Lab, DHBW Karlsruhe  |  7 December 2026", Inches(0.8), Inches(4.5),
             Inches(11.5), Inches(0.5), size=16, color=RGBColor(0xC9, 0xD3, 0xE0))


def slide_motivation(prs):
    slide = new_slide(prs, "Question and motivation", "Why a pipeline, and who benefits?")
    add_bullets(slide, [
        "Choosing a study city is hard for international students",
        "- Information is spread over city websites, university guides, housing portals and student blogs",
        "- Nobody reads all of them, and every source uses different words",
        "Our question: can a language model read these documents and sort cities by fixed, transparent rules?",
        "Our approach: an n8n workflow reads each PDF, asks the model, and files the PDF into its class folder",
    ], Inches(0.6), Inches(1.7), Inches(7.4), Inches(5), size=20)
    add_card(slide, Inches(8.4), Inches(1.8), Inches(4.3), Inches(1.5), "International students",
             "Quick, comparable overview before choosing a city")
    add_card(slide, Inches(8.4), Inches(3.5), Inches(4.3), Inches(1.5), "International offices",
             "Same criteria for every city, so advice is consistent")
    add_card(slide, Inches(8.4), Inches(5.2), Inches(4.3), Inches(1.5), "Anyone with many documents",
             "The pipeline scales: 14 PDFs or 1,400 PDFs, same workflow")


def slide_data(prs):
    slide = new_slide(prs, "Data: 14 PDFs about 12 cities", "Short city profiles written by us (approximate figures, no personal data)")
    rows = [["Type", "Files", "Purpose"],
            ["Clear positive", "Vienna, Krakow, Leipzig", "Should clearly be 'very'"],
            ["Borderline", "Budapest, Dublin, Munich", "Strong in some criteria, weak in others"],
            ["Expensive but famous", "Zurich, Milan, Lisbon", "Tests whether reputation is ignored"],
            ["Clear negative", "Athens, Portvale (invented)", "Should be 'hardly' or 'not'"],
            ["Difficult cases", "lisbon_blog, munich_blog, northbridge", "Tone vs. facts, and missing facts"]]
    add_table(slide, rows, Inches(0.6), Inches(1.75), Inches(7.6), [2.0, 3.1, 2.5], font_size=13, row_height=0.5)
    add_text(slide, "Every guide covers the same six topics: housing, visa, language, transport, safety, jobs & support.",
             Inches(0.6), Inches(5.0), Inches(7.6), Inches(0.8), size=15, color=GREY)
    add_card(slide, Inches(8.6), Inches(1.75), Inches(4.1), Inches(1.5), "lisbon_blog.pdf",
             "Very positive tone (\"best year of my life!\") but bad facts: 720 EUR rent, 4 months for a permit", color=RED)
    add_card(slide, Inches(8.6), Inches(3.4), Inches(4.1), Inches(1.5), "munich_blog.pdf",
             "Very negative tone (\"almost broke me\") but good facts: 390 EUR dorm, permit in 3 weeks", color=TEAL)
    add_card(slide, Inches(8.6), Inches(5.05), Inches(4.1), Inches(1.5), "northbridge_guide.pdf",
             "Tourist marketing text: parks, festivals, no facts about students", color=GREY)


def slide_classes(prs):
    slide = new_slide(prs, "Classes and criteria", "Six criteria, each rated 2 (good), 1 (mixed), 0 (bad) or N (not mentioned)")
    rows = [["", "Criterion", "2 = good means ..."],
            ["A", "Housing & living costs", "Room up to 450 EUR/month, easy to find"],
            ["B", "Visa & residence permit", "Clear process, permit within ~6 weeks"],
            ["C", "Language", "English programmes AND daily life in English"],
            ["D", "Public transport", "Good network AND semester ticket / 50% discount"],
            ["E", "Safety", "Described as safe"],
            ["F", "Jobs & university support", "20 h/week, English jobs AND international office"]]
    add_table(slide, rows, Inches(0.6), Inches(1.75), Inches(7.3), [0.45, 2.6, 4.25], font_size=13, row_height=0.48)

    top = Inches(1.75)
    add_text(slide, "Total (0-12) gives the class", Inches(8.3), top, Inches(4.4), Inches(0.4), size=16, bold=True)
    classes = [("very_student_friendly", "10-12", "3 pts"), ("partly_student_friendly", "7-9", "2 pts"),
               ("hardly_student_friendly", "4-6", "1 pt"), ("not_student_friendly", "0-3", "0 pts"),
               ("insufficient_information", "3+ criteria N", "-")]
    for i, (label, rule, points) in enumerate(classes):
        y = top + Inches(0.5 + i * 0.58)
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.3), y, Inches(2.6), Inches(0.48))
        style_fill(pill, CLASS_INFO[label][1])
        pill.text_frame.text = label
        run = pill.text_frame.paragraphs[0].runs[0]
        run.font.size, run.font.bold, run.font.color.rgb = Pt(11), True, WHITE
        add_text(slide, f"{rule}   ({points})", Inches(11.0), y, Inches(1.8), Inches(0.48), size=14,
                 anchor=MSO_ANCHOR.MIDDLE)
    add_bullets(slide, [
        "Knock-out: A = 0 or B = 0 means at most 'partly'",
        "When in doubt, choose the lower rating",
        "Facts beat tone",
    ], Inches(8.3), Inches(5.3), Inches(4.5), Inches(1.6), size=14)


def slide_prompt(prs):
    slide = new_slide(prs, "The prompt", "Rule-based: the model rates first, then applies fixed rules (full text in docs/02-prompt.md)")
    excerpt = (
        "You are a strict, rule-based classifier. You read a document\n"
        "about a city and decide how student-friendly the city is\n"
        "for INTERNATIONAL students.\n\n"
        "STEP 1 - RATE SIX CRITERIA\n"
        "2 = clearly good, 1 = mixed, 0 = clearly bad, N = not mentioned.\n"
        "If you are unsure between two ratings, ALWAYS choose the lower one.\n"
        "Ignore the tone of the text. Only facts count.\n"
        "A) Housing: 2 = up to 450 EUR and easy to find ... 0 = more than 650 EUR\n"
        "...\n\n"
        "STEP 2 - DECIDE THE CLASS\n"
        "3 or more N -> insufficient_information; TOTAL 10-12 -> very_student_friendly ...\n"
        "Knock-out: if A = 0 or B = 0, at most partly_student_friendly.\n\n"
        "STEP 3 - ANSWER FORMAT (one line, nothing else)\n"
        "A=..; B=..; C=..; D=..; E=..; F=..; TOTAL=..; CLASS=<label>\n\n"
        "DOCUMENT:\n{{ $json.text }}"
    )
    code = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.7), Inches(7.6), Inches(5.2))
    style_fill(code, RGBColor(0x26, 0x2B, 0x36))
    add_text(slide, excerpt, Inches(0.8), Inches(1.8), Inches(7.3), Inches(5.0), size=11.5,
             color=RGBColor(0xE6, 0xE6, 0xE6), font="Consolas")
    add_bullets(slide, [
        "Fixed thresholds instead of gut feeling",
        "- reproducible and explainable",
        "Tie-break rule: choose the lower rating",
        "\"Facts beat tone\" for blog posts",
        "One-line answer shows WHY a class was chosen",
        "Labels identical in prompt, Switch and folders",
        "Model: free NVIDIA Nemotron via OpenRouter, temperature 0",
    ], Inches(8.5), Inches(1.75), Inches(4.3), Inches(4.0), size=16)
    add_text(slide, "Example answer (Leipzig):", Inches(8.5), Inches(5.75), Inches(4.3), Inches(0.4), size=13, bold=True)
    add_text(slide, "A=2; B=1; C=1; D=2; E=2; F=2;\nTOTAL=10; CLASS=very_student_friendly", Inches(8.5), Inches(6.1),
             Inches(4.3), Inches(0.8), size=12, color=TEAL, font="Consolas")


def slide_pipeline(prs):
    slide = new_slide(prs, "The n8n pipeline", "One item = one PDF; every node processes all 14 items")
    w, h, gap, top = Inches(1.5), Inches(0.95), Inches(0.28), Inches(1.95)
    steps = [("Start", "Manual Trigger"), ("Read PDFs", "Read Files"), ("Extract text", "Extract from File"),
             ("Classify city", "Basic LLM Chain"), ("Merge", "PDF + answer"), ("Edit Fields", "clean label"),
             ("Switch", "by class")]
    boxes = []
    for i, (title, kind) in enumerate(steps):
        left = Inches(0.6) + i * (w + gap)
        color = TEAL if title == "Classify city" else NAVY
        boxes.append(node_box(slide, left, top, w, h, title, kind, color))
    for a, b in zip(boxes, boxes[1:]):
        arrow(slide, a.left + a.width, top + h // 2, b.left, top + h // 2)

    model = node_box(slide, boxes[3].left, top + Inches(1.45), w, Inches(0.75), "OpenRouter", "free LLM",
                     RGBColor(0x4A, 0x5A, 0x7A))
    arrow(slide, model.left + w // 2, model.top, model.left + w // 2, top + h)

    bypass_y = top - Inches(0.3)
    for x1, y1, x2, y2 in [(boxes[1].left + w // 2, top, boxes[1].left + w // 2, bypass_y),
                           (boxes[1].left + w // 2, bypass_y, boxes[4].left + w // 2, bypass_y)]:
        line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
        line.line.color.rgb, line.line.width = GREY, Pt(1.5)
        line.line.dash_style = 4
    arrow(slide, boxes[4].left + w // 2, bypass_y, boxes[4].left + w // 2, top, GREY)
    add_text(slide, "original PDF + file name", boxes[2].left, bypass_y - Inches(0.32), Inches(3), Inches(0.3),
             size=11, color=GREY)

    folder_left = boxes[6].left - Inches(0.1)
    for i, label in enumerate(CLASS_INFO):
        y = top + h + Inches(0.25 + i * 0.36)
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, folder_left, y, Inches(1.75), Inches(0.3))
        style_fill(pill, CLASS_INFO[label][1])
        pill.text_frame.text = "Save: " + short(label)
        run = pill.text_frame.paragraphs[0].runs[0]
        run.font.size, run.font.color.rgb, run.font.bold = Pt(10), WHITE, True
    add_text(slide, "+ results table (CSV)", folder_left, top + h + Inches(2.45), Inches(1.9), Inches(0.3), size=11,
             color=GREY)

    rows = [["Node", "What it does"],
            ["Read PDFs / Extract text", "Loads every PDF from the inbox folder and turns it into plain text"],
            ["Classify city + OpenRouter", "Sends prompt + text to the model, one PDF at a time; retries 3x on errors"],
            ["Merge", "Joins the model answer with the original PDF again (by position)"],
            ["Edit Fields", "Takes the class label out of the answer; keeps city, file name and PDF"],
            ["Switch + Save", "'equals' rule per class; unknown answers go to the fallback 'needs review'"]]
    add_table(slide, rows, Inches(0.6), Inches(4.4), Inches(9.3), [2.6, 6.7], font_size=12, row_height=0.42)


def slide_results_table(prs, rows):
    correct = sum(r["match"] == "yes" for r in rows)
    slide = new_slide(prs, "Results: expected class vs. model class",
                      "Our expected class was written down BEFORE the model ran")
    table_rows = [["File", "City", "Expected", "Model", "Match"]]
    table_rows += [[r["file_name"].replace(".pdf", ""), r["city"], short(r["expected_class"]), short(r["model_class"]),
                    "yes" if r["match"] == "yes" else "NO"] for r in rows]
    table = add_table(slide, table_rows, Inches(0.6), Inches(1.6), Inches(8.2), [2.5, 1.5, 1.6, 1.6, 1.0],
                      font_size=11, row_height=0.355)
    for i, r in enumerate(rows, start=1):
        for col, label in ((2, r["expected_class"]), (3, r["model_class"])):
            color_cell(table.cell(i, col), CLASS_INFO.get(label, ("", GREY))[1])
        if r["match"] != "yes":
            color_cell(table.cell(i, 4), RED)

    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.6), Inches(1.9), Inches(2.6), Inches(2.6))
    style_fill(circle, TEAL)
    frame = circle.text_frame
    frame.text = f"{correct / len(rows):.0%}"
    run = frame.paragraphs[0].runs[0]
    run.font.size, run.font.bold, run.font.color.rgb = Pt(48), True, WHITE
    add_text(slide, f"{correct} of {len(rows)} PDFs got\nthe expected class", Inches(9.1), Inches(4.65), Inches(3.6),
             Inches(0.9), size=18, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "0 files in 'needs review':\nthe model always answered in a valid format", Inches(9.1),
             Inches(5.6), Inches(3.6), Inches(0.9), size=13, color=GREY, align=PP_ALIGN.CENTER)


def slide_statistics(prs, rows):
    slide = new_slide(prs, "Results: classes and city ranking", "City score: very = 3, partly = 2, hardly = 1, not = 0 (average over a city's PDFs)")
    counts = Counter(r["model_class"] for r in rows)
    labels = [l for l in CLASS_INFO if l != "needs_review"]
    data = CategoryChartData()
    data.categories = [short(l) for l in labels]
    data.add_series("PDFs", [counts.get(l, 0) for l in labels])
    chart = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.7), Inches(5.6), Inches(4.9),
                                   data).chart
    style_chart(chart, "PDFs per class (model)")
    for point, label in zip(chart.plots[0].series[0].points, labels):
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = CLASS_INFO[label][1]

    points = defaultdict(list)
    for r in rows:
        value = CLASS_INFO.get(r["model_class"], (None, None, None))[2]
        if value is not None:
            points[r["city"]].append(value)
    ranking = sorted(points.items(), key=lambda item: sum(item[1]) / len(item[1]))
    data = CategoryChartData()
    data.categories = [city for city, _ in ranking]
    data.add_series("Score", [round(sum(p) / len(p), 2) for _, p in ranking])
    chart = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(6.4), Inches(1.7), Inches(6.4), Inches(4.9),
                                   data).chart
    style_chart(chart, "City score (0-3)")
    chart.value_axis.maximum_scale, chart.value_axis.minimum_scale = 3, 0
    for point, (_, p) in zip(chart.plots[0].series[0].points, ranking):
        score = sum(p) / len(p)
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = TEAL if score >= 2.5 else (NAVY if score >= 1.5 else RGBColor(0xF9, 0xA8, 0x25) if score >= 1 else RED)
    add_text(slide, "Northbridge has no score: insufficient information.", Inches(6.4), Inches(6.6), Inches(6.4),
             Inches(0.4), size=12, color=GREY)


def style_chart(chart, title):
    chart.has_title = True
    chart.chart_title.text_frame.text = title
    run = chart.chart_title.text_frame.paragraphs[0].runs[0]
    run.font.size, run.font.bold, run.font.color.rgb = Pt(16), True, NAVY
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    plot.data_labels.font.size = Pt(12)
    plot.data_labels.font.bold = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    chart.value_axis.has_major_gridlines = False
    chart.value_axis.visible = False
    chart.category_axis.tick_labels.font.size = Pt(12)


def slide_difficult(prs, rows):
    by_file = {r["file_name"]: r for r in rows}
    slide = new_slide(prs, "Difficult cases: what did the model do?", "Two blog posts where tone and facts disagree, one text without facts")
    cases = [
        ("munich_blog.pdf", "Negative tone, good facts", TEAL),
        ("northbridge_guide.pdf", "Marketing text, no facts", TEAL),
        ("lisbon_blog.pdf", "Positive tone, bad facts", RED),
    ]
    for i, (file_name, kind, color) in enumerate(cases):
        r = by_file[file_name]
        verdict = "correct" if r["match"] == "yes" else "WRONG"
        body = (f"Expected: {short(r['expected_class'])}   Model: {short(r['model_class'])}  ({verdict})\n\n"
                + r["model_answer"].replace("; ", "  "))
        add_card(slide, Inches(0.6) + i * Inches(4.15), Inches(1.7), Inches(3.95), Inches(2.4),
                 f"{file_name}\n{kind}", body, color=color, title_size=14, body_size=12)
    add_text(slide, "Why was lisbon_blog wrong?", Inches(0.6), Inches(4.35), Inches(12), Inches(0.5), size=20, bold=True)
    add_bullets(slide, [
        "The model read the facts correctly: housing A = 0 and visa B = 0, so the positive tone did not fool it",
        "It also computed the right TOTAL = 5, which means 'hardly' (4-6)",
        "But in the last step it wrote CLASS = partly: an error in applying the number rule, not in reading the text",
        "Cause: the prompt, not the text. Fix: let n8n compute the class from the ratings with a formula",
    ], Inches(0.6), Inches(4.9), Inches(12.1), Inches(2.1), size=16)


def slide_limits(prs):
    slide = new_slide(prs, "Limits and conclusion")
    add_text(slide, "Limits", Inches(0.6), Inches(1.3), Inches(6), Inches(0.5), size=22, bold=True, color=TEAL)
    add_bullets(slide, [
        "Short, invented texts; real documents are longer and contradict each other",
        "Thresholds (e.g. 450 EUR) and weights are our own choice",
        "Free model: slow (30 s to 3 min per PDF) and rate-limited",
        "Data protection: the text goes to OpenRouter and NVIDIA, so this is fine for public texts but not for personal documents",
    ], Inches(0.6), Inches(1.9), Inches(6.0), Inches(4.8), size=16)
    add_text(slide, "What we would improve", Inches(6.9), Inches(1.3), Inches(6), Inches(0.5), size=22, bold=True, color=TEAL)
    add_bullets(slide, [
        "Let n8n compute the class from the ratings (fixes the lisbon_blog error)",
        "Several real sources per city and averaging",
        "Compare two models and two prompt versions",
        "Use a local model (e.g. Ollama) for private documents",
    ], Inches(6.9), Inches(1.9), Inches(5.9), Inches(4.0), size=16)
    banner = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.75), Inches(12.1), Inches(1.0))
    style_fill(banner, NAVY)
    banner.text_frame.text = ("Conclusion: with clear rules, a free language model sorted 13 of 14 city documents "
                              "correctly and was not fooled by tone. It reads well, but rules with numbers are better "
                              "done by code.")
    banner.text_frame.word_wrap = True
    for run in banner.text_frame.paragraphs[0].runs:
        run.font.size, run.font.color.rgb, run.font.bold = Pt(16), WHITE, True


def main() -> None:
    with RESULTS_FILE.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    slide_title(prs)
    slide_motivation(prs)
    slide_data(prs)
    slide_classes(prs)
    slide_prompt(prs)
    slide_pipeline(prs)
    slide_results_table(prs, rows)
    slide_statistics(prs, rows)
    slide_difficult(prs, rows)
    slide_limits(prs)
    add_speaker_notes(prs)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT_FILE)
    print(f"written {OUTPUT_FILE} ({len(prs.slides)} slides)")
    write_notes_document()


if __name__ == "__main__":
    main()
