from textmarker.pdf_docx_checker.alignment_quality import measure_alignment_quality
from textmarker.pdf_docx_checker.sequential_alignment import align_documents
from textmarker.pdf_docx_checker.structured_document import StructuredDocument, PdfPage, PdfTextBlock, PdfLine, DocxParagraph, normalize_trace


def doc_pair(values):
    lines = tuple(PdfLine(f'l{i}', value, normalize_trace(value), None) for i, value in enumerate(values))
    block = PdfTextBlock('b', '\n'.join(values), normalize_trace('\n'.join(values)), None, lines)
    pdf = StructuredDocument('p', 'p', 'pdf', (PdfPage('page', 1, (block,)),))
    docx = StructuredDocument('d', 'd', 'docx', paragraphs=tuple(DocxParagraph(f'p{i}', value, normalize_trace(value), (), i + 1) for i, value in enumerate(values)))
    return pdf, docx


def test_reference_quality_metrics_have_explicit_units():
    pdf, docx = doc_pair(['Chapter one', 'Chapter two'])
    reference = align_documents(pdf, docx); predicted = align_documents(pdf, docx)
    quality = measure_alignment_quality(predicted, reference)
    assert (quality.true_positives, quality.false_positives, quality.false_negatives) == (2, 0, 0)
    assert quality.precision == quality.recall == quality.f1 == quality.position_accuracy == 1.0
