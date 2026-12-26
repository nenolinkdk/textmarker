"""E.4 structural comparison and non-mutating correction plans."""
from dataclasses import dataclass
import hashlib

from .sequential_alignment import AlignmentResult


STRUCTURAL_CATEGORIES = ('MISSING_LINE_BREAK', 'EXTRA_LINE_BREAK', 'MISPLACED_LINE_BREAK', 'MERGED_PARAGRAPHS', 'SPLIT_PARAGRAPH', 'MISPLACED_PARAGRAPH_BREAK')
OPERATIONS = ('INSERT_BOUNDARY', 'DELETE_BOUNDARY', 'MOVE_BOUNDARY', 'CHANGE_BOUNDARY_TYPE', 'CHANGE_SPACING')


@dataclass(frozen=True)
class StructuralFinding:
    finding_id: str
    category: str
    alignment_id: str
    pdf_boundary_id: str | None
    docx_boundary_id: str | None
    token_position: int
    evidence: tuple[str, ...]
    rationale: str
    confidence: str


@dataclass(frozen=True)
class TransformationOperation:
    operation_id: str
    finding_id: str
    operation_type: str
    original_position: int | None
    proposed_position: int | None
    original_boundary_type: str | None
    proposed_boundary_type: str | None
    evidence: tuple[str, ...]
    preconditions: tuple[str, ...]
    expected_result: str
    reversible: bool = True


@dataclass(frozen=True)
class CorrectionPlan:
    plan_id: str
    operations: tuple[TransformationOperation, ...]
    valid: bool
    errors: tuple[str, ...] = ()


def _id(prefix, *values):
    return prefix + hashlib.sha1('|'.join(str(value) for value in values).encode()).hexdigest()[:12].upper()


def _boundaries(position):
    if position is None: return ()
    # A boundary at the end of the current aligned unit is an alignment
    # delimiter, not an internal structural difference.  In particular, a
    # one-line PDF unit and a DOCX paragraph otherwise produce one false
    # positive for every paragraph in a large document.
    return tuple(boundary for boundary in position.boundaries
                 if boundary.kind in ('manual_line', 'line', 'paragraph')
                 and not boundary.boundary_id.endswith('-paragraph-start')
                 and (boundary.kind != 'line' or boundary.classification == 'INTENTIONAL_BREAK')
                 and boundary.normalized_offset < len(position.normalized_text))


def analyze_structural_integrity(alignments: tuple[AlignmentResult, ...]):
    findings, diagnostics = [], []
    for alignment in alignments:
        if alignment.pdf is None or alignment.docx is None:
            diagnostics.append((alignment.alignment_id, 'no-corresponding-position')); continue
        if alignment.confidence not in ('exact', 'strong'):
            diagnostics.append((alignment.alignment_id, 'alignment-uncertain')); continue
        if alignment.pdf.normalized_text != alignment.docx.normalized_text:
            diagnostics.append((alignment.alignment_id, 'text-sequence-not-identical')); continue
        pdf_bounds, docx_bounds = _boundaries(alignment.pdf), _boundaries(alignment.docx)
        if not pdf_bounds and not docx_bounds: continue
        if all(b.kind == 'paragraph' for b in pdf_bounds + docx_bounds) and len(pdf_bounds) != len(docx_bounds):
            category = 'MERGED_PARAGRAPHS' if len(pdf_bounds) > len(docx_bounds) else 'SPLIT_PARAGRAPH'
            boundary = pdf_bounds[0] if pdf_bounds else docx_bounds[0]
            findings.append(StructuralFinding(_id('STRUCT-', alignment.alignment_id, category), category, alignment.alignment_id, pdf_bounds[0].boundary_id if pdf_bounds else None, docx_bounds[0].boundary_id if docx_bounds else None, boundary.token_index, ('identical-token-sequence', f'boundary-count:{len(pdf_bounds)}:{len(docx_bounds)}'), 'Identisk tekstsekvens med dokumenterede forskellige afsnitsgrænser.', 'documented'))
            continue
        # Compare internal boundaries by token position.  Paragraph-end
        # boundaries are not internal boundaries and must not hide a missing
        # line break earlier in a merged paragraph.
        pdf_internal = tuple(b for b in pdf_bounds if b.kind != 'paragraph')
        docx_internal = tuple(b for b in docx_bounds if b.kind != 'paragraph')
        if len(pdf_internal) != len(docx_internal):
            category = 'MERGED_PARAGRAPHS' if len(pdf_internal) > len(docx_internal) else 'SPLIT_PARAGRAPH'
            for index, boundary in enumerate(pdf_internal if len(pdf_internal) > len(docx_internal) else docx_internal):
                other = (docx_internal[index] if index < len(docx_internal) else None) if category == 'MERGED_PARAGRAPHS' else (pdf_internal[index] if index < len(pdf_internal) else None)
                if category == 'MERGED_PARAGRAPHS' and other is not None and boundary.token_index == other.token_index:
                    continue
                evidence = ('identical-token-sequence', f'boundary-count:{len(pdf_internal)}:{len(docx_internal)}', 'boundary-position-unmatched')
                findings.append(StructuralFinding(_id('STRUCT-', alignment.alignment_id, category, boundary.boundary_id), category, alignment.alignment_id, boundary.boundary_id if category == 'MERGED_PARAGRAPHS' else None, other.boundary_id if other else None, boundary.token_index, evidence, 'Identisk tekstsekvens med dokumenterede forskellige tekstgrænser.', 'documented'))
            continue
        for pdf_boundary, docx_boundary in zip(pdf_bounds, docx_bounds):
            if pdf_boundary.kind != docx_boundary.kind:
                category = 'MISPLACED_LINE_BREAK' if 'line' in (pdf_boundary.kind, docx_boundary.kind) else 'MISPLACED_PARAGRAPH_BREAK'
                findings.append(StructuralFinding(_id('STRUCT-', alignment.alignment_id, category, pdf_boundary.boundary_id), category, alignment.alignment_id, pdf_boundary.boundary_id, docx_boundary.boundary_id, docx_boundary.token_index, ('identical-token-sequence', 'boundary-type-difference'), 'Identisk tekstsekvens med forskellig observeret grænsetype.', 'documented'))
            elif pdf_boundary.token_index != docx_boundary.token_index:
                category = 'MISPLACED_LINE_BREAK' if pdf_boundary.kind == 'line' else 'MISPLACED_PARAGRAPH_BREAK'
                findings.append(StructuralFinding(_id('STRUCT-', alignment.alignment_id, category, pdf_boundary.boundary_id), category, alignment.alignment_id, pdf_boundary.boundary_id, docx_boundary.boundary_id, docx_boundary.token_index, ('identical-token-sequence', 'boundary-token-position-difference'), 'Identisk tekstsekvens med forskudt tekstgrænse.', 'documented'))
    return tuple(findings), tuple(diagnostics)


def build_correction_plan(findings: tuple[StructuralFinding, ...]) -> CorrectionPlan:
    operations = []
    for finding in findings:
        operation_type = 'MOVE_BOUNDARY' if finding.category.startswith('MISPLACED_') else 'INSERT_BOUNDARY' if finding.category in ('MISSING_LINE_BREAK', 'SPLIT_PARAGRAPH') else 'DELETE_BOUNDARY'
        operations.append(TransformationOperation(_id('OP-', finding.finding_id), finding.finding_id, operation_type, None, finding.token_position, None, None, finding.evidence, ('text-sequence-unchanged', 'manual-approval-required'), 'Strukturel grænse ændres uden ændring af tekstsekvens.', True))
    plan = CorrectionPlan(_id('PLAN-', *(finding.finding_id for finding in findings)), tuple(operations), True)
    return validate_correction_plan(plan)


def validate_correction_plan(plan: CorrectionPlan) -> CorrectionPlan:
    errors = []
    if len({op.operation_id for op in plan.operations}) != len(plan.operations): errors.append('duplicate-operation-id')
    if any(op.operation_type not in OPERATIONS for op in plan.operations): errors.append('unsupported-operation')
    if any(not op.reversible for op in plan.operations): errors.append('non-reversible-operation')
    return CorrectionPlan(plan.plan_id, plan.operations, not errors, tuple(errors))
