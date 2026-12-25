"""E.3 strict text-integrity analysis over E.2 alignments."""
from dataclasses import dataclass
from difflib import SequenceMatcher
import hashlib
import re

from .sequential_alignment import AlignmentResult


@dataclass(frozen=True)
class TextIntegrityFinding:
    finding_id: str
    category: str
    alignment_id: str
    pdf_position: tuple[str, ...]
    docx_position: tuple[str, ...]
    pdf_text: str
    docx_text: str
    context_before: str
    context_after: str
    evidence: tuple[str, ...]
    rationale: str
    confidence: str


@dataclass(frozen=True)
class TextIntegrityDiagnostic:
    alignment_id: str
    reason: str
    pdf_text: str
    docx_text: str


def _tokens(text):
    return tuple(re.findall(r"\w+|[^\w\s]", text.casefold(), re.UNICODE))


def _id(alignment_id, category, index):
    return "TEXT-" + hashlib.sha1(f"{alignment_id}|{category}|{index}".encode()).hexdigest()[:12].upper()


def analyze_text_integrity(alignments: tuple[AlignmentResult, ...]):
    findings, diagnostics = [], []
    for alignment in alignments:
        if alignment.pdf is None or alignment.docx is None:
            diagnostics.append(TextIntegrityDiagnostic(alignment.alignment_id, "unmatched-or-no-corresponding-position", alignment.pdf.raw_text if alignment.pdf else "", alignment.docx.raw_text if alignment.docx else "")); continue
        if alignment.confidence not in ("exact", "strong"):
            diagnostics.append(TextIntegrityDiagnostic(alignment.alignment_id, "alignment-not-strong-enough-for-finding", alignment.pdf.raw_text, alignment.docx.raw_text)); continue
        pdf_tokens, docx_tokens = _tokens(alignment.pdf.normalized_text), _tokens(alignment.docx.normalized_text)
        if pdf_tokens == docx_tokens:
            continue
        matcher = SequenceMatcher(a=pdf_tokens, b=docx_tokens, autojunk=False)
        opcodes = [opcode for opcode in matcher.get_opcodes() if opcode[0] != "equal"]
        if not opcodes:
            continue
        for index, (tag, i1, i2, j1, j2) in enumerate(opcodes):
            pdf_text = " ".join(pdf_tokens[i1:i2]); docx_text = " ".join(docx_tokens[j1:j2])
            if tag == "delete": category, rationale = "MISSING_TEXT", "PDF-passage mangler i den korresponderende alignmentposition."
            elif tag == "insert": category, rationale = "EXTRA_TEXT", "DOCX-passage findes i den korresponderende alignmentposition, men ikke i PDF-passage."
            else: category, rationale = "CHANGED_TEXT", "Korresponderende tokenpassager er forskellige på samme alignmentposition."
            evidence = ("corresponding-alignment", f"token-opcode:{tag}", f"pdf-token-range:{i1}:{i2}", f"docx-token-range:{j1}:{j2}")
            findings.append(TextIntegrityFinding(_id(alignment.alignment_id, category, index), category, alignment.alignment_id, alignment.pdf.unit_ids, alignment.docx.unit_ids, pdf_text, docx_text, "", "", evidence, rationale, "documented"))
    return tuple(findings), tuple(diagnostics)
