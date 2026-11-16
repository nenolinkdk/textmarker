from pathlib import Path
import json
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1] / "data" / "pdf_docx_examples"
ROOT.mkdir(parents=True, exist_ok=True)
pages = [
    ["Den gamle station", "Regnen faldt stille over byen.", "Et gult lys blinkede i ventesalen."],
    ["På perronen", '"Vi må af sted nu," sagde Anna.'],
    ["Afrejsen", "Toget forsvandt i tågen."],
]
pdf = ROOT / "pdf_docx_example_original.pdf"
canvas = Canvas(str(pdf), pagesize=A4)
for page in pages:
    y = 260 * mm
    for text in page:
        canvas.drawString(25 * mm, y, text)
        y -= 10 * mm
    canvas.showPage()
canvas.save()

doc = Document()
for text in [
    "Den gamle station", "Regnen faldt stille over byen.", "På perronen",
    '"Vi må af sted straks," sagde Anna.', "Toget forsvandt i tågen.",
    "Toget forsvandt i tågen.", "Ekstra afsnit fra konverteringen.",
]:
    doc.add_paragraph(text)
doc.save(ROOT / "pdf_docx_example_converted.docx")

(ROOT / "manifest.json").write_text(json.dumps({"expected": [
    {"category": "CHANGED_TEXT", "pdf_page": 2, "pdf_excerpt": "Vi må af sted nu", "docx_excerpt": "Vi må af sted straks"},
    {"category": "REPEATED_TEXT", "pdf_page": 3, "pdf_excerpt": "Toget forsvandt i tågen."},
    {"category": "EXTRA_TEXT", "pdf_page": None, "docx_excerpt": "Ekstra afsnit fra konverteringen."},
    {"category": "MISSING_TEXT", "pdf_page": 1, "pdf_excerpt": "Et gult lys blinkede i ventesalen."},
]}, ensure_ascii=False, indent=2), encoding="utf-8")
