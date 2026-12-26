from docx import Document

from textmarker.pdf_docx_checker.structured_document import extract_structured_docx
from textmarker.pdf_docx_checker.position_resolver import ResolverState, resolve_text_span


def make_doc(path):
    doc = Document(); paragraph = doc.add_paragraph(); paragraph.add_run('The quiet '); bold = paragraph.add_run('war'); bold.bold = True; paragraph.add_run(' had begun.')
    doc.add_paragraph('The quiet war had begun.')
    doc.save(path)


def test_resolves_span_across_multiple_runs_and_preserves_xml_paths(tmp_path):
    source = tmp_path / 'source.docx'; make_doc(source); model = extract_structured_docx(source)
    result = resolve_text_span(source, model, model.paragraphs[0].paragraph_id, 0, 13, 'The quiet war', '', ' had')
    assert result.state == ResolverState.RESOLVED
    assert result.run_ids == ('body-p1-r0', 'body-p1-r1')
    assert len(result.xml_paths) == 2 and result.text == 'The quiet war'


def test_rejects_changed_document_and_raw_text_or_context(tmp_path):
    source = tmp_path / 'source.docx'; make_doc(source); model = extract_structured_docx(source)
    assert resolve_text_span(source, model, model.paragraphs[0].paragraph_id, 0, 3, 'Wrong').state == ResolverState.REJECTED
    result = resolve_text_span(source, model, model.paragraphs[0].paragraph_id, 0, 3, 'The', 'Nope')
    assert result.state == ResolverState.REJECTED and result.diagnostic == 'context-mismatch'
    altered = tmp_path / 'altered.docx'; doc = Document(); doc.add_paragraph('Changed text'); doc.save(altered)
    assert resolve_text_span(altered, model, model.paragraphs[0].paragraph_id, 0, 3, 'The').state == ResolverState.REJECTED


def test_resolves_multiple_positions_in_same_paragraph_without_shift(tmp_path):
    source = tmp_path / 'source.docx'; make_doc(source); model = extract_structured_docx(source); paragraph = model.paragraphs[0]
    first = resolve_text_span(source, model, paragraph.paragraph_id, 0, 3, 'The')
    second = resolve_text_span(source, model, paragraph.paragraph_id, 10, 13, 'war')
    assert first.state == second.state == ResolverState.RESOLVED
    assert first.run_spans[0][1:] == (0, 3)
    assert second.run_spans[0][1:] == (0, 3)
