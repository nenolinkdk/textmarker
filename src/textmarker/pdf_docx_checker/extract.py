from pathlib import Path
from .models import DocumentSnapshot, Segment

def extract_pdf(path):
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PyMuPDF er ikke installeret; PDF-kontrol kræver pakken PyMuPDF.") from exc
    doc = fitz.open(str(path)); segments=[]
    for page_no, page in enumerate(doc, 1):
        text = page.get_text("text") or ""
        for line in text.splitlines():
            if line.strip(): segments.append(Segment(len(segments), line.strip(), page_no, "line"))
    if not segments:
        raise ValueError("PDF'en har ikke et brugbart tekstlag. OCR understøttes ikke i denne version.")
    return DocumentSnapshot(Path(path).name, tuple(segments), len(doc), len(segments))

def extract_docx(path):
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("python-docx er ikke installeret; DOCX-kontrol kræver pakken python-docx.") from exc
    doc=Document(str(path)); segments=[]; idx=0
    for paragraph in doc.paragraphs:
        if paragraph.text.strip(): segments.append(Segment(idx, paragraph.text, idx + 1)); idx += 1
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if paragraph.text.strip(): segments.append(Segment(idx, paragraph.text, idx + 1, "table")); idx += 1
    return DocumentSnapshot(Path(path).name, tuple(segments), 0, len(segments))
