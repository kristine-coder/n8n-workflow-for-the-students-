"""Turn every city profile (.txt) into a PDF and prepare the n8n folders.

Usage:  python scripts/make_pdfs.py
"""
from pathlib import Path

from fpdf import FPDF

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROFILES_DIR = PROJECT_DIR / "city-profiles"

# n8n may only read and write files inside ~/.n8n-files (default security setting).
CITIES_DIR = Path.home() / ".n8n-files" / "cities"
INBOX_DIR = CITIES_DIR / "inbox"
OUTPUT_FOLDERS = [
    "very_student_friendly",
    "partly_student_friendly",
    "hardly_student_friendly",
    "not_student_friendly",
    "insufficient_information",
    "needs_review",
    "results",
]


def text_to_pdf(text: str, pdf_path: Path) -> None:
    lines = text.strip().splitlines()
    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 9, lines[0], new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    for line in lines[1:]:
        if not line.strip():
            pdf.ln(3)
            continue
        is_heading = len(line) < 40 and not line.endswith(".")
        pdf.set_font("Helvetica", "B" if is_heading else "", 12 if is_heading else 11)
        pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")

    pdf.output(str(pdf_path))


def main() -> None:
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    for folder in OUTPUT_FOLDERS:
        (CITIES_DIR / folder).mkdir(parents=True, exist_ok=True)

    for txt_file in sorted(PROFILES_DIR.glob("*.txt")):
        pdf_path = INBOX_DIR / f"{txt_file.stem}.pdf"
        text_to_pdf(txt_file.read_text(encoding="utf-8"), pdf_path)
        print(f"created {pdf_path}")


if __name__ == "__main__":
    main()
