"""E.5 strict finding projection boundary.

This adapter prepares documented findings for the existing export contract;
uncertain diagnostics never cross this boundary.
"""
from dataclasses import dataclass
from .text_integrity import TextIntegrityFinding
from .structural_integrity import StructuralFinding, TransformationOperation


STRUCTURAL_GREEN = '008000'


@dataclass(frozen=True)
class ProjectedFinding:
    finding_id: str
    category: str
    alignment_id: str
    docx_position: tuple[str, ...]
    marker_color: str
    comment_text: str
    evidence: tuple[str, ...]


def project_findings(text_findings=(), structural_findings=(), operations=()):
    operations_by_finding = {operation.finding_id: operation for operation in operations}
    projected = []
    for finding in text_findings:
        if finding.confidence != 'documented': continue
        projected.append(ProjectedFinding(finding.finding_id, finding.category, finding.alignment_id, finding.docx_position, 'legacy-text-color', finding.rationale, finding.evidence))
    for finding in structural_findings:
        if finding.confidence != 'documented': continue
        operation = operations_by_finding.get(finding.finding_id)
        operation_text = operation.operation_type if operation else 'ingen planoperation'
        comment = (f'{finding.category}. Nuværende grænse: {finding.docx_boundary_id}. '
                   f'Forventet grænse: {finding.pdf_boundary_id}. Foreslået operation: {operation_text}. '
                   f'Alignment: {finding.alignment_id}.')
        projected.append(ProjectedFinding(finding.finding_id, finding.category, finding.alignment_id, (finding.docx_boundary_id,) if finding.docx_boundary_id else (), STRUCTURAL_GREEN, comment, finding.evidence))
    ids = [finding.finding_id for finding in projected]
    if len(ids) != len(set(ids)): raise ValueError('Dublerede finding-ID’er må ikke projekteres.')
    return tuple(projected)
