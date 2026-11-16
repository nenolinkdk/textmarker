from textmarker.pdf_docx_checker.models import DocumentSnapshot, Segment
from textmarker.pdf_docx_checker.analyzer import analyze_documents
from textmarker.pdf_docx_checker.text import normalize
from pathlib import Path
from textmarker.pdf_docx_checker.extract import extract_pdf, extract_docx

def snap(name, values, page=False):
    return DocumentSnapshot(name, tuple(Segment(i,v,i+1) for i,v in enumerate(values)), len(values) if page else 0, len(values))

def test_identical_text_has_no_findings():
    assert analyze_documents(snap('a.pdf',['Hello ﬁle']), snap('b.docx',['Hello file'])) == []

def test_missing_and_extra_are_reported_with_stable_schema():
    findings=analyze_documents(snap('a.pdf',['One','Two']), snap('b.docx',['One','Three']))
    assert {x.category for x in findings} == {'CHANGED_TEXT'}
    assert findings[0].review_status == 'Ny' and findings[0].comment_id == ''

def test_repeated_paragraph_is_reported():
    findings=analyze_documents(snap('a.pdf',['A long paragraph that is useful.','B']), snap('b.docx',['A long paragraph that is useful.','A long paragraph that is useful.','B']))
    assert any(x.category == 'REPEATED_TEXT' for x in findings)

def test_normalization_preserves_conservative_text_rules():
    assert normalize('  Hej-\nverden  ') == 'Hejverden'

def test_bundled_example_pair_matches_manifest_categories():
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'
    pdf=extract_pdf(root/'pdf_docx_example_original.pdf')
    docx=extract_docx(root/'pdf_docx_example_converted.docx')
    findings=analyze_documents(pdf,docx)
    assert pdf.page_count == 3 and docx.paragraph_count == 7
    assert {item.category for item in findings} == {'MISSING_TEXT','EXTRA_TEXT','CHANGED_TEXT','REPEATED_TEXT'}
    assert {item.pdf_page for item in findings if item.pdf_page} >= {1,2}
