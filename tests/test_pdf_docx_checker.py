from textmarker.pdf_docx_checker.models import DocumentSnapshot, Segment
from textmarker.pdf_docx_checker.analyzer import analyze_documents
from textmarker.pdf_docx_checker.text import normalize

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
