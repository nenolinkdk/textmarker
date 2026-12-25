from textmarker.pdf_docx_checker.sequential_alignment import align_documents, validate_alignments
from textmarker.pdf_docx_checker.structured_document import StructuredDocument, PdfPage, PdfTextBlock, PdfLine, DocxParagraph, normalize_trace


def _pdf(lines):
    pdf_lines = tuple(PdfLine(f'line-{i}', text, normalize_trace(text), None) for i, text in enumerate(lines))
    block = PdfTextBlock('block-1', '\n'.join(lines), normalize_trace('\n'.join(lines)), None, pdf_lines)
    return StructuredDocument('p', 'p.pdf', 'pdf', (PdfPage('page-1', 1, (block,)),))


def _docx(paragraphs):
    return StructuredDocument('d', 'd.docx', 'docx', paragraphs=tuple(
        DocxParagraph(f'p-{i}', text, normalize_trace(text), (), i) for i, text in enumerate(paragraphs, 1)))


def test_identical_line_wrapping_aligns_without_a_text_finding():
    results = align_documents(_pdf(['It did not sound like an explosion.', 'It sounded like truth.']), _docx(['It did not sound like an explosion. It sounded like truth.']))
    assert len(results) == 1 and results[0].alignment_type == '2:1'
    assert results[0].confidence == 'strong'
    assert results[0].pdf.raw_text.startswith('It did not')


def test_alignment_supports_one_to_many_and_many_to_one():
    one_many = align_documents(_pdf(['A first passage', 'A second passage']), _docx(['A first passage', 'A second passage']))
    assert all(result.alignment_type == '1:1' for result in one_many)
    result = align_documents(_pdf(['A first passage A second passage']), _docx(['A first passage', 'A second passage']))
    assert result[0].alignment_type == '1:2'
    result = align_documents(_pdf(['A first passage', 'A second passage']), _docx(['A first passage A second passage']))
    assert result[0].alignment_type == '2:1'


def test_unmatched_and_uncertain_passages_are_not_findings():
    results = align_documents(_pdf(['Known passage', 'PDF-only passage']), _docx(['Known passage']))
    assert any(result.alignment_type == 'UNMATCHED_PDF' for result in results)
    assert any(result.alignment_type == 'UNMATCHED_DOCX' for result in align_documents(_pdf(['Known passage']), _docx(['Known passage', 'DOCX-only passage'])))
    assert all(result.alignment_type not in ('MISSING_TEXT', 'CHANGED_TEXT') for result in results)
    assert validate_alignments(results) == ()


def test_alignment_ids_and_order_are_deterministic_with_repeated_text():
    pdf, docx = _pdf(['Repeated sentence.', 'Unique later chapter.']), _docx(['Repeated sentence.', 'Unique later chapter.'])
    first = align_documents(pdf, docx); second = align_documents(pdf, docx)
    assert first == second
    assert [r.pdf.unit_ids for r in first if r.pdf] == [('line-0',), ('line-1',)]
