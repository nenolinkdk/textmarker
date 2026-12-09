"""Generate synthetic I.8B24A PDFs and a human-readable expectation manifest."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import json

ROOT = Path(__file__).parents[1] / "tests" / "fixtures" / "pdf_silent_errors"
TEXT = "Kapitel {n}. Dette er kendt romantekst med dialog: ‘Bonjour, säger han.’ Æ ø å ß é."

def make(name, pages, image_pages=(), text_fn=None):
    out = ROOT / f"{name}.pdf"; c = canvas.Canvas(str(out), pagesize=A4)
    for n in range(1, pages + 1):
        if n not in image_pages:
            value = text_fn(n) if callable(text_fn) else (text_fn or TEXT).format(n=n)
            c.setFont("Times-Roman", 11); c.drawString(72, 760, value)
            c.drawString(72, 740, "Dette afsnit gentages ikke og er kun testdata.")
        c.showPage()
    c.save(); return out

def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    scenarios = [
        ("PDF01_plain_novel", 2, (), "Romantekst"), ("PDF02_special_chars", 1, (), "Specialtegn"),
        ("PDF03_ligatures", 1, (), "fi fl ff"), ("PDF04_hyphenation", 1, (), "ord-\ndeling"),
        ("PDF05_multiple_blocks", 1, (), "Blokke"), ("PDF06_reading_order", 1, (), "Rækkefølge"),
        ("PDF07_image_only", 1, (1,), "Billede"), ("PDF08_mixed_image_text", 2, (2,), "Blandet"),
        ("PDF09_duplicate_layer", 1, (), "Dobbelt"), ("PDF10_legitimate_blank", 2, (2,), "Tom side"),
        ("PDF11_headers_footers", 3, (), "Gentaget header"), ("PDF12_unicode_anomaly", 1, (), "Unicode �"),
        ("PDF18_novel_chapters_dialogue", 10, (), "Kapitel og dialog"), ("PDF19_weak_ocr", 1, (), "OCR tekst"),
        ("PDF20_low_legitimate_text", 2, (), "Kort"),
    ]
    manifest = []
    for name, count, images, label in scenarios:
        make(name, count, images, lambda n, label=label: f"{label} {n}. {TEXT.format(n=n)}")
        manifest.append({"id": name[:5].upper(), "file": f"{name}.pdf", "expected_visible_text": label, "expected_status": "complete", "expected_findings": [], "forbidden_findings": ["PARSER_ERROR"]})
    # Negative and simulated-parser cases use metadata-only entries; they are not conflated with real PDF tests.
    for name, status in (("PDF13_corrupt", "failed"), ("PDF14_encrypted", "failed"), ("PDF15_primary_error_simulated", "failed"), ("PDF16_secondary_error_simulated", "failed"), ("PDF17_cancel_simulated", "cancelled")):
        manifest.append({"id": name[:5].upper(), "file": None, "simulated": True, "expected_status": status, "expected_findings": ["PARSER_ERROR"] if status == "failed" else [], "forbidden_findings": []})
    (ROOT / "manifest.json").write_text(json.dumps({"scenarios": manifest}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__": main()
