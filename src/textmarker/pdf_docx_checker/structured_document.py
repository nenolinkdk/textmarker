"""E.1 structured document representations.

This module deliberately stops before alignment and classification.  It keeps
raw extraction data alongside a traceable normalized view so later phases can
choose their own comparison granularity without losing source positions.
"""
from dataclasses import dataclass, field
from pathlib import Path
import re
import unicodedata

from .text import _LIGATURES


@dataclass(frozen=True)
class NormalizedText:
    raw: str
    normalized: str
    normalized_to_raw: tuple[int, ...]
    transformations: tuple[str, ...] = ()


@dataclass(frozen=True)
class TextBoundary:
    boundary_id: str
    kind: str  # visual_line, manual_line, paragraph, page, block
    raw_offset: int
    normalized_offset: int
    token_index: int
    observed: bool = True
    inferred: bool = False
    gap_after: float | None = None
    classification: str = "UNCERTAIN_BOUNDARY"
    classification_evidence: tuple[str, ...] = ()


def normalize_trace(raw: str) -> NormalizedText:
    raw = raw or ""
    out, mapping, transformations = [], [], []
    previous_space = False
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch in "\r\n\t\f\v":
            if not previous_space:
                out.append(" "); mapping.append(i)
            previous_space = True; transformations.append("whitespace-collapse")
            i += 1; continue
        if ch.isspace():
            if not previous_space:
                out.append(" "); mapping.append(i)
            previous_space = True; transformations.append("whitespace-collapse")
            i += 1; continue
        previous_space = False
        expanded = unicodedata.normalize("NFC", ch).translate(_LIGATURES)
        if expanded != ch: transformations.append("unicode-ligature")
        for item in expanded:
            out.append(item); mapping.append(i)
        i += 1
    normalized = "".join(out).strip()
    if normalized != "".join(out): transformations.append("outer-whitespace-trim")
    left = len("".join(out)) - len("".join(out).lstrip())
    mapping = mapping[left:left + len(normalized)]
    return NormalizedText(raw, normalized, tuple(mapping), tuple(dict.fromkeys(transformations)))


@dataclass(frozen=True)
class PdfLine:
    line_id: str
    raw: str
    text: NormalizedText
    bbox: tuple[float, float, float, float] | None
    spans: tuple[dict, ...] = ()
    line_index: int = 0
    boundaries: tuple[TextBoundary, ...] = ()


@dataclass(frozen=True)
class PdfTextBlock:
    block_id: str
    raw: str
    text: NormalizedText
    bbox: tuple[float, float, float, float] | None
    lines: tuple[PdfLine, ...]
    block_index: int = 0
    boundaries: tuple[TextBoundary, ...] = ()


@dataclass(frozen=True)
class PdfPage:
    page_id: str
    page_number: int
    blocks: tuple[PdfTextBlock, ...]
    width: float | None = None
    height: float | None = None
    boundaries: tuple[TextBoundary, ...] = ()


@dataclass(frozen=True)
class DocxRun:
    run_id: str
    raw: str
    text: NormalizedText
    start: int
    end: int
    manual_breaks: tuple[str, ...] = ()
    tabs: int = 0
    style: dict = field(default_factory=dict)
    xml_path: str = ""


@dataclass(frozen=True)
class DocxParagraph:
    paragraph_id: str
    raw: str
    text: NormalizedText
    runs: tuple[DocxRun, ...]
    paragraph_index: int
    container: str = "body"
    page_breaks: int = 0
    boundaries: tuple[TextBoundary, ...] = ()


@dataclass(frozen=True)
class StructuredDocument:
    document_id: str
    source_path: str
    kind: str
    pdf_pages: tuple[PdfPage, ...] = ()
    paragraphs: tuple[DocxParagraph, ...] = ()

    @property
    def raw_text(self) -> str:
        if self.kind == "pdf":
            return "\n".join(line.raw for page in self.pdf_pages for block in page.blocks for line in block.lines)
        return "\n".join(paragraph.raw for paragraph in self.paragraphs)

    @property
    def normalized_text(self) -> str:
        return normalize_trace(self.raw_text).normalized


def reconstruct_raw(document: StructuredDocument) -> str:
    return document.raw_text


def _token_index(text: str, offset: int) -> int:
    return len(re.findall(r"\S+", text[:offset]))


def _boundary(kind, boundary_id, raw, raw_offset, observed=True, inferred=False, gap_after=None):
    traced = normalize_trace(raw)
    normalized_offset = sum(1 for source in traced.normalized_to_raw if source < raw_offset)
    return TextBoundary(boundary_id, kind, raw_offset, normalized_offset, _token_index(raw, raw_offset), observed, inferred, gap_after)


def _semantic_line_boundary(line, next_line, block_bbox, page_width=None):
    """Return conservative evidence for a sentence-like PDF line boundary.

    PyMuPDF exposes visual lines only.  A line is promoted to a structural
    candidate only when punctuation, next-line casing, and available geometry
    agree.  This deliberately does not treat every visual line break as a
    document boundary.
    """
    text = (line.get("text") or "".join(span.get("text", "") for span in line.get("spans", ()))).rstrip()
    following = (next_line.get("text") or "".join(span.get("text", "") for span in next_line.get("spans", ()))).lstrip()
    if not text or not following:
        return False
    bbox = line.get("bbox") or ()
    block_width = (block_bbox or (0, 0, 0, 0))[2] - (block_bbox or (0, 0, 0, 0))[0]
    line_width = (bbox[2] - bbox[0]) if len(bbox) >= 4 else 0
    # A short, punctuation-terminated line with a clear right-hand margin is
    # strong evidence; punctuation/case alone is insufficient for wrapped text.
    available_width = page_width or block_width
    first_word = following.split()[0] if following.split() else following
    next_width = sum(float(span.get("bbox", (0, 0, 0, 0))[2] - span.get("bbox", (0, 0, 0, 0))[0]) for span in next_line.get("spans", ()) if span.get("text", "").strip())
    remaining = (block_bbox[2] - line.get("bbox", (0, 0, 0, 0))[2]) if block_bbox and line.get("bbox") else 0
    punctuation = text[-1] in ".!?…:;”\")]}"
    case_transition = following[:1].isupper()
    fits_next_word = bool(next_width and remaining >= next_width + 2)
    evidence = (f"remaining-space:{remaining:.2f}", f"next-word-width:{next_width:.2f}", f"next-word-fits:{fits_next_word}", f"punctuation:{punctuation}", f"case-transition:{case_transition}")
    if fits_next_word:
        return "AUTOMATIC_WRAP", evidence
    if punctuation and case_transition:
        return "INTENTIONAL_BREAK", evidence
    return "UNCERTAIN_BOUNDARY", evidence


def validate_document(document: StructuredDocument) -> tuple[str, ...]:
    errors = []
    if not document.document_id or not document.source_path:
        errors.append("missing-document-identity")
    if document.kind == "pdf":
        ids = [line.line_id for page in document.pdf_pages for block in page.blocks for line in block.lines]
        if len(ids) != len(set(ids)): errors.append("duplicate-pdf-line-id")
    elif document.kind == "docx":
        ids = [paragraph.paragraph_id for paragraph in document.paragraphs]
        if len(ids) != len(set(ids)): errors.append("duplicate-docx-paragraph-id")
        for paragraph in document.paragraphs:
            if "".join(run.raw for run in paragraph.runs) != paragraph.raw:
                errors.append(f"run-reconstruction:{paragraph.paragraph_id}")
    else:
        errors.append("unsupported-document-kind")
    return tuple(errors)


def extract_structured_pdf(path) -> StructuredDocument:
    import fitz
    path = Path(path); pdf = fitz.open(str(path)); pages = []
    for page_number, page in enumerate(pdf, 1):
        blocks = []
        for block_index, block in enumerate(page.get_text("dict").get("blocks", ())):
            if block.get("type") != 0: continue
            lines = []
            source_lines = tuple(block.get("lines", ()))
            for line_index, line in enumerate(source_lines):
                spans = tuple(line.get("spans", ()))
                raw = "".join(span.get("text", "") for span in spans)
                if not raw.strip(): continue
                bbox = tuple(line.get("bbox", ())) or None
                boundary = ()
                if line_index < len(source_lines) - 1:
                    classification, evidence = _semantic_line_boundary(line, source_lines[line_index + 1], block.get("bbox"), float(page.rect.width))
                    boundary = (_boundary("line", f"pdf-p{page_number}-b{block_index}-l{line_index}-end", raw, len(raw), True, True),)
                    boundary = (TextBoundary(boundary[0].boundary_id, boundary[0].kind, boundary[0].raw_offset, boundary[0].normalized_offset, boundary[0].token_index, True, True, boundary[0].gap_after, classification, evidence),)
                lines.append(PdfLine(f"pdf-p{page_number}-b{block_index}-l{line_index}", raw, normalize_trace(raw), bbox, spans, line_index, boundary))
            if lines:
                raw = "\n".join(line.raw for line in lines)
                blocks.append(PdfTextBlock(f"pdf-p{page_number}-b{block_index}", raw, normalize_trace(raw), tuple(block.get("bbox", ())) or None, tuple(lines), block_index, (_boundary("block", f"pdf-p{page_number}-b{block_index}-end", raw, len(raw)),)))
        pages.append(PdfPage(f"pdf-p{page_number}", page_number, tuple(blocks), float(page.rect.width), float(page.rect.height), (TextBoundary(f"pdf-p{page_number}-page-end", "page", 0, 0, 0),)))
    pdf.close()
    document = StructuredDocument(path.name, str(path.resolve()), "pdf", tuple(pages))
    errors = validate_document(document)
    if errors: raise ValueError("Ugyldig struktureret PDF-model: " + ", ".join(errors))
    return document


def _docx_paragraph(paragraph, paragraph_index, container, prefix):
    runs, offset = [], 0
    for run_index, run in enumerate(paragraph.runs):
        raw = run.text or ""
        xml = run._r
        breaks = tuple("page" if child.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}type") == "page" else "line" for child in xml.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}br"))
        tabs = len(xml.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tab"))
        style = {"bold": bool(run.bold), "italic": bool(run.italic), "underline": bool(run.underline), "style": run.style.name if run.style else None}
        runs.append(DocxRun(f"{prefix}-r{run_index}", raw, normalize_trace(raw), offset, offset + len(raw), breaks, tabs, style, f"{prefix}/r[{run_index}]") )
        offset += len(raw)
    raw = paragraph.text or ""
    breaks = sum(run.manual_breaks.count("page") for run in runs)
    boundaries = [TextBoundary(f"{prefix}-paragraph-start", "paragraph", 0, 0, 0)]
    offset = 0
    for run in runs:
        for break_index, break_kind in enumerate(run.manual_breaks):
            boundaries.append(_boundary(break_kind, f"{run.run_id}-break-{break_index}", raw, run.start + min(offset, len(run.raw)), True, False))
        offset += len(run.raw)
    boundaries.append(_boundary("paragraph", f"{prefix}-paragraph-end", raw, len(raw)))
    return DocxParagraph(f"{prefix}-p{paragraph_index}", raw, normalize_trace(raw), tuple(runs), paragraph_index, container, breaks, tuple(boundaries))


def extract_structured_docx(path) -> StructuredDocument:
    from docx import Document
    path = Path(path); doc = Document(str(path)); paragraphs = []
    for index, paragraph in enumerate(doc.paragraphs, 1):
        if paragraph.text or paragraph.runs:
            paragraphs.append(_docx_paragraph(paragraph, index, "body", f"body-p{index}"))
    table_index = 0
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    table_index += 1
                    paragraphs.append(_docx_paragraph(paragraph, table_index, "table", f"table-p{table_index}"))
    document = StructuredDocument(path.name, str(path.resolve()), "docx", paragraphs=tuple(paragraphs))
    errors = validate_document(document)
    if errors: raise ValueError("Ugyldig struktureret DOCX-model: " + ", ".join(errors))
    return document
