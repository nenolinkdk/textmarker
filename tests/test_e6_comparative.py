import fitz
from docx import Document

from textmarker.pdf_docx_checker.structured_document import extract_structured_pdf, extract_structured_docx
from textmarker.pdf_docx_checker.sequential_alignment import align_documents
from textmarker.pdf_docx_checker.text_integrity import analyze_text_integrity


def test_real_synthetic_pdf_and_docx_pair_keeps_identical_text_clean(tmp_path):
    pdf_path = tmp_path / 'reference.pdf'; docx_path = tmp_path / 'converted.docx'
    pdf = fitz.open(); page = pdf.new_page(); page.insert_text((72, 72), 'The quiet war had begun.\nIt sounded like truth.')
    pdf.save(pdf_path); pdf.close()
    doc = Document(); doc.add_paragraph('The quiet war had begun. It sounded like truth.'); doc.save(docx_path)
    alignments = align_documents(extract_structured_pdf(pdf_path), extract_structured_docx(docx_path))
    findings, diagnostics = analyze_text_integrity(alignments)
    assert findings == ()
    assert not diagnostics


def test_real_synthetic_pair_reports_concrete_missing_word(tmp_path):
    pdf_path = tmp_path / 'reference.pdf'; docx_path = tmp_path / 'converted.docx'
    pdf = fitz.open(); page = pdf.new_page(); page.insert_text((72, 72), 'The quiet war had begun that evening.')
    pdf.save(pdf_path); pdf.close()
    doc = Document(); doc.add_paragraph('The quiet war begun that evening.'); doc.save(docx_path)
    alignments = align_documents(extract_structured_pdf(pdf_path), extract_structured_docx(docx_path))
    findings, _ = analyze_text_integrity(alignments)
    assert any(f.category == 'MISSING_TEXT' for f in findings)
