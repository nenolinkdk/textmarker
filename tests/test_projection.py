from textmarker.pdf_docx_checker.projection import project_findings, STRUCTURAL_GREEN
from textmarker.pdf_docx_checker.structural_integrity import StructuralFinding, build_correction_plan


def test_only_documented_structural_findings_are_projected_green():
    finding = StructuralFinding('STRUCT-1', 'MISPLACED_PARAGRAPH_BREAK', 'ALIGN-1', 'pdf-b', 'docx-b', 8, ('identical-token-sequence',), 'Moved boundary', 'documented')
    projected = project_findings(structural_findings=(finding,))
    assert len(projected) == 1 and projected[0].marker_color == STRUCTURAL_GREEN
    assert 'MOVE' not in projected[0].comment_text or 'operation' in projected[0].comment_text


def test_uncertain_structural_findings_are_diagnostic_only():
    finding = StructuralFinding('STRUCT-2', 'MISPLACED_LINE_BREAK', 'ALIGN-2', 'pdf-b', 'docx-b', 4, (), 'uncertain', 'uncertain')
    assert project_findings(structural_findings=(finding,)) == ()


def test_projection_rejects_duplicate_ids():
    finding = StructuralFinding('STRUCT-3', 'MERGED_PARAGRAPHS', 'ALIGN-3', 'pdf-b', 'docx-b', 4, (), 'merged', 'documented')
    try:
        project_findings(structural_findings=(finding, finding))
    except ValueError:
        return
    assert False, 'duplicate projection must fail closed'
