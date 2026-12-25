from textmarker.pdf_docx_checker.sequential_alignment import align_documents
from textmarker.pdf_docx_checker.structured_document import StructuredDocument, PdfPage, PdfTextBlock, PdfLine, DocxParagraph, normalize_trace
from textmarker.pdf_docx_checker.text_integrity import analyze_text_integrity


def _pdf(text):
    line = PdfLine('pdf-line', text, normalize_trace(text), None)
    block = PdfTextBlock('pdf-block', text, normalize_trace(text), None, (line,))
    return StructuredDocument('pdf', 'pdf', 'pdf', (PdfPage('page', 1, (block,)),))


def _docx(text):
    paragraph = DocxParagraph('docx-para', text, normalize_trace(text), (), 1)
    return StructuredDocument('docx', 'docx', 'docx', paragraphs=(paragraph,))


def _find(pdf, docx):
    return analyze_text_integrity(align_documents(_pdf(pdf), _docx(docx)))


def test_identical_text_and_line_breaks_have_no_findings():
    findings, diagnostics = _find('The quiet war had begun.', 'The quiet war had begun.')
    assert findings == () and diagnostics == ()


def test_concrete_missing_extra_and_changed_tokens_are_documented():
    missing, _ = _find('The quiet war had begun.', 'The quiet war begun.')
    extra, _ = _find('The quiet war begun.', 'The quiet war had begun.')
    changed, _ = _find('The quiet war had begun that evening in the town.', 'The quiet conflict had begun that evening in the town.')
    assert {f.category for f in missing} == {'MISSING_TEXT'}
    assert {f.category for f in extra} == {'EXTRA_TEXT'}
    assert {f.category for f in changed} == {'CHANGED_TEXT'}
    assert all(f.confidence == 'documented' and f.alignment_id for f in changed)


def test_unmatched_and_uncertain_alignment_is_diagnostic_only():
    alignments = align_documents(_pdf('PDF-only passage.'), _docx('DOCX-only passage.'))
    findings, diagnostics = analyze_text_integrity(alignments)
    assert findings == () and diagnostics


def test_ligature_and_unicode_equivalence_does_not_create_finding():
    findings, diagnostics = _find('A ﬁne café.', 'A fine café.')
    assert findings == () and diagnostics == ()
