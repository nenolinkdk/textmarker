from zipfile import ZipFile
from docx import Document

from textmarker.pdf_docx_checker.export_adapter import export_resolved_markers
from textmarker.pdf_docx_checker.position_resolver import ResolverState, ResolvedPosition
from textmarker.pdf_docx_checker.projection import ProjectedFinding, STRUCTURAL_GREEN


def test_adapter_exports_only_resolved_positions_and_preserves_source(tmp_path):
    source = tmp_path / 'source.docx'; output = tmp_path / 'marked.docx'
    doc = Document(); doc.add_paragraph('A sentence.'); doc.save(source); original = source.read_bytes()
    projected = (ProjectedFinding('STRUCT-1', 'MISPLACED_PARAGRAPH_BREAK', 'ALIGN-1', ('docx-p1',), STRUCTURAL_GREEN, 'Move boundary.', ('evidence',)), ProjectedFinding('STRUCT-2', 'MISPLACED_LINE_BREAK', 'ALIGN-2', ('docx-p1',), STRUCTURAL_GREEN, 'Uncertain.', ('evidence',)))
    positions = {'STRUCT-1': ResolvedPosition(ResolverState.RESOLVED, 'hash', 'body-p1-p1', ('body-p1-r0',), 0, 1, (('body-p1-r0', 0, 1),), ('body-p1/r[0]',), 'A', '', ''), 'STRUCT-2': ResolvedPosition(ResolverState.REJECTED, 'hash', 'body-p1-p1', (), 0, 1, (), (), '', '', '', diagnostic='ambiguous')}
    outcomes = export_resolved_markers(source, output, projected, positions)
    assert source.read_bytes() == original
    assert [outcome.status for outcome in outcomes] == ['DIAGNOSTIC_ONLY', 'EXPORTED'] or [outcome.status for outcome in outcomes] == ['EXPORTED', 'DIAGNOSTIC_ONLY']
    with ZipFile(output) as archive: assert b'marker-id' in archive.read('word/document.xml')
