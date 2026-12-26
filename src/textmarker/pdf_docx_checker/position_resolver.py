"""E.7.1 fail-closed DOCX XML position resolver."""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from zipfile import ZipFile
import hashlib

from docx import Document
from .structured_document import StructuredDocument, DocxParagraph, TextBoundary


class ResolverState(str, Enum):
    UNRESOLVED = 'UNRESOLVED'; RESOLVING = 'RESOLVING'; VALIDATING = 'VALIDATING'; RESOLVED = 'RESOLVED'; REJECTED = 'REJECTED'; FAILED = 'FAILED'


@dataclass(frozen=True)
class ResolvedPosition:
    state: ResolverState
    document_sha256: str
    paragraph_id: str
    run_ids: tuple[str, ...]
    raw_start: int
    raw_end: int
    run_spans: tuple[tuple[str, int, int], ...]
    xml_paths: tuple[str, ...]
    text: str
    before: str
    after: str
    boundary_id: str | None = None
    diagnostic: str = ''


def _sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _paragraph(model: StructuredDocument, paragraph_id: str) -> DocxParagraph | None:
    return next((p for p in model.paragraphs if p.paragraph_id == paragraph_id), None)


def resolve_text_span(path, model: StructuredDocument, paragraph_id: str, raw_start: int, raw_end: int, expected_text: str, context_before='', context_after='') -> ResolvedPosition:
    digest = _sha(path)
    try:
        if model.kind != 'docx' or model.source_path != str(Path(path).resolve()):
            return ResolvedPosition(ResolverState.REJECTED, digest, paragraph_id, (), raw_start, raw_end, (), (), '', '', '', diagnostic='document-identity-mismatch')
        paragraph = _paragraph(model, paragraph_id)
        if paragraph is None or not (0 <= raw_start <= raw_end <= len(paragraph.raw)):
            return ResolvedPosition(ResolverState.REJECTED, digest, paragraph_id, (), raw_start, raw_end, (), (), '', '', '', diagnostic='invalid-paragraph-or-range')
        text = paragraph.raw[raw_start:raw_end]
        if text != expected_text:
            return ResolvedPosition(ResolverState.REJECTED, digest, paragraph_id, (), raw_start, raw_end, (), (), text, '', '', diagnostic='raw-text-mismatch')
        before = paragraph.raw[max(0, raw_start - len(context_before)):raw_start]
        after = paragraph.raw[raw_end:raw_end + len(context_after)]
        if context_before and before != context_before or context_after and after != context_after:
            return ResolvedPosition(ResolverState.REJECTED, digest, paragraph_id, (), raw_start, raw_end, (), (), text, before, after, diagnostic='context-mismatch')
        spans = []; xml_paths = []; run_ids = []
        for run in paragraph.runs:
            start, end = max(raw_start, run.start), min(raw_end, run.end)
            if start < end or (raw_start == raw_end == run.start):
                spans.append((run.run_id, start - run.start, end - run.start)); xml_paths.append(run.xml_path); run_ids.append(run.run_id)
        if not spans and raw_start != raw_end:
            return ResolvedPosition(ResolverState.REJECTED, digest, paragraph_id, (), raw_start, raw_end, (), (), text, before, after, diagnostic='no-run-span')
        return ResolvedPosition(ResolverState.RESOLVED, digest, paragraph_id, tuple(run_ids), raw_start, raw_end, tuple(spans), tuple(xml_paths), text, before, after)
    except Exception as exc:
        return ResolvedPosition(ResolverState.FAILED, digest, paragraph_id, (), raw_start, raw_end, (), (), '', '', '', diagnostic=str(exc))


def resolve_boundary(path, model: StructuredDocument, paragraph_id: str, boundary: TextBoundary) -> ResolvedPosition:
    paragraph = _paragraph(model, paragraph_id)
    if paragraph is None:
        return ResolvedPosition(ResolverState.REJECTED, _sha(path), paragraph_id, (), boundary.raw_offset, boundary.raw_offset, (), (), '', '', '', boundary.boundary_id, 'paragraph-not-found')
    result = resolve_text_span(path, model, paragraph_id, boundary.raw_offset, boundary.raw_offset, '')
    spans, run_ids, paths = result.run_spans, result.run_ids, result.xml_paths
    if result.state == ResolverState.RESOLVED and not spans:
        for run in paragraph.runs:
            if run.start <= boundary.raw_offset <= run.end:
                spans = ((run.run_id, boundary.raw_offset - run.start, boundary.raw_offset - run.start),)
                run_ids = (run.run_id,); paths = (run.xml_path,); break
    return ResolvedPosition(result.state, result.document_sha256, result.paragraph_id, run_ids, result.raw_start, result.raw_end, spans, paths, result.text, result.before, result.after, boundary.boundary_id, result.diagnostic)
