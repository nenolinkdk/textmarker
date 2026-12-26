from textmarker.pdf_docx_checker.sequential_alignment import AlignmentPosition, AlignmentResult
from textmarker.pdf_docx_checker.structured_document import TextBoundary
from textmarker.pdf_docx_checker.structural_integrity import analyze_structural_integrity, build_correction_plan


def test_real_pdf_extraction_retains_sentence_like_structural_candidates(tmp_path):
    import fitz
    path = tmp_path / 'boundaries.pdf'
    pdf = fitz.open()
    page = pdf.new_page(width=600, height=400)
    page.insert_textbox(fitz.Rect(50, 50, 550, 250),
                        'This was a different quiet.\nA constructed one.\nA quiet that felt arranged.',
                        fontsize=12)
    pdf.save(path); pdf.close()
    from textmarker.pdf_docx_checker.structured_document import extract_structured_pdf
    document = extract_structured_pdf(path)
    lines = [line for page in document.pdf_pages for block in page.blocks for line in block.lines]
    assert len(lines) == 3
    assert sum(1 for line in lines if any(b.kind == 'line' for b in line.boundaries)) == 2


def alignment(pdf_bounds, docx_bounds, pdf_text='it did not sound like an explosion it sounded like truth'):
    pdf = AlignmentPosition('pdf', ('pdf-p1',), pdf_text, pdf_text, 0, 10, tuple(pdf_bounds))
    docx = AlignmentPosition('docx', ('docx-p1',), pdf_text, pdf_text, 0, 10, tuple(docx_bounds))
    return AlignmentResult('ALIGN-REFERENCE', '1:1', pdf, docx, ('pdf-p1',), ('normalized-unit-equality',), 'exact')


def test_identical_text_with_moved_paragraph_boundary_gets_one_move_operation():
    pdf = TextBoundary('pdf-boundary', 'paragraph', 35, 35, 7)
    docx = TextBoundary('docx-boundary', 'paragraph', 39, 39, 8)
    findings, diagnostics = analyze_structural_integrity((alignment((pdf,), (docx,)),))
    assert diagnostics == () and len(findings) == 1
    assert findings[0].category == 'MISPLACED_PARAGRAPH_BREAK'
    plan = build_correction_plan(findings)
    assert plan.valid and plan.operations[0].operation_type == 'MOVE_BOUNDARY'
    assert plan.operations[0].reversible


def test_different_boundary_counts_are_merged_or_split_without_text_finding():
    pdf = (TextBoundary('p1', 'paragraph', 10, 10, 2), TextBoundary('p2', 'paragraph', 20, 20, 4))
    docx = (TextBoundary('d1', 'paragraph', 20, 20, 4),)
    findings, _ = analyze_structural_integrity((alignment(pdf, docx),))
    assert findings[0].category == 'MERGED_PARAGRAPHS'
    assert build_correction_plan(findings).operations[0].operation_type == 'DELETE_BOUNDARY'


def test_visual_line_breaks_are_not_structural_findings_and_uncertain_is_diagnostic():
    visual = TextBoundary('visual', 'visual_line', 10, 10, 2)
    findings, diagnostics = analyze_structural_integrity((alignment((visual,), ()),))
    assert findings == () and diagnostics == ()
    uncertain = AlignmentResult('ALIGN-UNCERTAIN', '1:1', alignment((visual,), (visual,)).pdf, alignment((visual,), (visual,)).docx, (), (), 'uncertain')
    findings, diagnostics = analyze_structural_integrity((uncertain,))
    assert findings == () and diagnostics


def test_conflicting_plan_is_rejected():
    findings, _ = analyze_structural_integrity((alignment((TextBoundary('p', 'paragraph', 1, 1, 1),), (TextBoundary('d', 'paragraph', 2, 2, 2),)),))
    plan = build_correction_plan(findings)
    assert plan.valid


def test_terminal_pdf_line_and_docx_paragraph_are_functionally_equivalent():
    pdf = TextBoundary('pdf-line-end', 'line', 100, 100, 10)
    docx = TextBoundary('docx-paragraph-end', 'paragraph', 100, 100, 10)
    result = alignment((pdf,), (docx,))
    findings, diagnostics = analyze_structural_integrity((result,))
    assert findings == () and diagnostics == ()
