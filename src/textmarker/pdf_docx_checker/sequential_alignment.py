"""E.2 ordered PDF/DOCX alignment, without finding classification or export."""
from dataclasses import dataclass
from difflib import SequenceMatcher
import hashlib
import re

from .structured_document import StructuredDocument, TextBoundary, normalize_trace


@dataclass(frozen=True)
class AlignmentPosition:
    document_kind: str
    unit_ids: tuple[str, ...]
    raw_text: str
    normalized_text: str
    token_start: int
    token_end: int
    boundaries: tuple[TextBoundary, ...] = ()


@dataclass(frozen=True)
class AlignmentResult:
    alignment_id: str
    alignment_type: str  # 1:1, 1:N, N:1, N:M, UNMATCHED_PDF, UNMATCHED_DOCX
    pdf: AlignmentPosition | None
    docx: AlignmentPosition | None
    anchors: tuple[str, ...]
    evidence: tuple[str, ...]
    confidence: str  # exact, strong, weak, uncertain; not a probability
    alternatives: tuple[str, ...] = ()


def _tokens(text):
    return tuple(re.findall(r"\w+|[^\w\s]", text.casefold(), re.UNICODE))


def _pdf_units(document):
    return [(line.line_id, line.raw, line.text.normalized, line.boundaries)
            for page in document.pdf_pages for block in page.blocks for line in block.lines]


def _docx_units(document):
    return [(p.paragraph_id, p.raw, p.text.normalized, p.boundaries) for p in document.paragraphs]


def _position(kind, units):
    raw = "\n".join(x[1] for x in units); normalized = " ".join(x[2] for x in units)
    tokens = _tokens(normalized)
    boundaries = tuple(boundary for unit in units for boundary in unit[3])
    return AlignmentPosition(kind, tuple(x[0] for x in units), raw, normalized, 0, len(tokens), boundaries)


def _id(pdf, docx, relation):
    value = f"{relation}|{','.join(x[0] for x in pdf)}|{','.join(x[0] for x in docx)}"
    return "ALIGN-" + hashlib.sha1(value.encode()).hexdigest()[:12].upper()


def _result(pdf_units, docx_units, relation, confidence, evidence, anchors=(), alternatives=()):
    pdf = _position("pdf", pdf_units) if pdf_units else None
    docx = _position("docx", docx_units) if docx_units else None
    return AlignmentResult(_id(pdf_units, docx_units, relation), relation, pdf, docx, tuple(anchors), tuple(evidence), confidence, tuple(alternatives))


def align_documents(pdf: StructuredDocument, docx: StructuredDocument) -> tuple[AlignmentResult, ...]:
    """Align ordered extracted units using exact anchors and local opcode blocks.

    SequenceMatcher is applied once to unit fingerprints. Equal blocks are
    exact anchors. Non-equal opcode blocks are kept as one local relation, so
    no finding is inferred from a textual difference at this stage. Complexity
    is O(P + D + matcher(P, D)); no all-pairs paragraph ratio scan is used.
    """
    p, d = _pdf_units(pdf), _docx_units(docx)
    fingerprints_p = [x[2] for x in p]; fingerprints_d = [x[2] for x in d]
    matcher = SequenceMatcher(a=fingerprints_p, b=fingerprints_d, autojunk=False)
    results = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        pu, du = p[i1:i2], d[j1:j2]
        if tag == "equal":
            for offset in range(min(len(pu), len(du))):
                results.append(_result(pu[offset:offset + 1], du[offset:offset + 1], "1:1", "exact", ("normalized-unit-equality",), (pu[offset][0],)))
            if len(pu) > len(du): results.append(_result(pu[len(du):], (), "UNMATCHED_PDF", "uncertain", ("ordered-gap",)))
            if len(du) > len(pu): results.append(_result((), du[len(pu):], "UNMATCHED_DOCX", "uncertain", ("ordered-gap",)))
            continue
        if tag == "delete":
            results.append(_result(pu, (), "UNMATCHED_PDF", "uncertain", ("ordered-gap",)))
            continue
        if tag == "insert":
            results.append(_result((), du, "UNMATCHED_DOCX", "uncertain", ("ordered-gap",)))
            continue
        combined_p = " ".join(x[2] for x in pu); combined_d = " ".join(x[2] for x in du)
        ratio = SequenceMatcher(a=_tokens(combined_p), b=_tokens(combined_d), autojunk=False).ratio()
        relation = f"{len(pu)}:{len(du)}"
        confidence = "strong" if ratio >= .85 else "weak" if ratio >= .55 else "uncertain"
        evidence = ("ordered-local-block", f"token-overlap:{ratio:.3f}")
        results.append(_result(pu, du, relation, confidence, evidence, tuple(x[0] for x in pu)))
    return tuple(results)


def validate_alignments(results: tuple[AlignmentResult, ...]) -> tuple[str, ...]:
    errors = []
    ids = [r.alignment_id for r in results]
    if len(ids) != len(set(ids)): errors.append("duplicate-alignment-id")
    for result in results:
        if result.alignment_type == "UNMATCHED_PDF" and result.docx is not None: errors.append("unmatched-pdf-has-docx")
        if result.alignment_type == "UNMATCHED_DOCX" and result.pdf is not None: errors.append("unmatched-docx-has-pdf")
        if result.confidence == "uncertain" and result.alignment_type not in ("UNMATCHED_PDF", "UNMATCHED_DOCX") and not result.evidence:
            errors.append("uncertain-without-evidence")
    return tuple(errors)
