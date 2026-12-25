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


@dataclass(frozen=True)
class PdfTextBlock:
    block_id: str
    raw: str
    text: NormalizedText
    bbox: tuple[float, float, float, float] | None
    lines: tuple[PdfLine, ...]
    block_index: int = 0


@dataclass(frozen=True)
class PdfPage:
    page_id: str
    page_number: int
    blocks: tuple[PdfTextBlock, ...]
    width: float | None = None
    height: float | None = None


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
            for line_index, line in enumerate(block.get("lines", ())):
                spans = tuple(line.get("spans", ()))
                raw = "".join(span.get("text", "") for span in spans)
                if not raw.strip(): continue
                bbox = tuple(line.get("bbox", ())) or None
                lines.append(PdfLine(f"pdf-p{page_number}-b{block_index}-l{line_index}", raw, normalize_trace(raw), bbox, spans, line_index))
            if lines:
                raw = "\n".join(line.raw for line in lines)
                blocks.append(PdfTextBlock(f"pdf-p{page_number}-b{block_index}", raw, normalize_trace(raw), tuple(block.get("bbox", ())) or None, tuple(lines), block_index))
        pages.append(PdfPage(f"pdf-p{page_number}", page_number, tuple(blocks), float(page.rect.width), float(page.rect.height)))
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
    return DocxParagraph(f"{prefix}-p{paragraph_index}", raw, normalize_trace(raw), tuple(runs), paragraph_index, container, breaks)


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
