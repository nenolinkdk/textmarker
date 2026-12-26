"""Minimal E.7.2 adapter from resolved projections to the existing DOCX writer."""
from dataclasses import dataclass
from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from .position_resolver import ResolvedPosition, ResolverState
from .projection import ProjectedFinding, STRUCTURAL_GREEN


@dataclass(frozen=True)
class ExportOutcome:
    finding_id: str
    status: str
    marker: str | None = None
    diagnostic: str = ''


def export_resolved_markers(source, destination, projections: tuple[ProjectedFinding, ...], positions: dict[str, ResolvedPosition]):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Outputfilen må være separat fra originalen.')
    outcomes = []
    for projection in projections:
        position = positions.get(projection.finding_id)
        if position is None or position.state != ResolverState.RESOLVED:
            outcomes.append(ExportOutcome(projection.finding_id, 'DIAGNOSTIC_ONLY', diagnostic='Positionen er ikke RESOLVED.'))
    accepted = [projection for projection in projections if positions.get(projection.finding_id) and positions[projection.finding_id].state == ResolverState.RESOLVED]
    copy2(source, destination); document = Document(str(destination))
    marker_no = 1
    for projection in accepted:
        position = positions[projection.finding_id]
        try:
            paragraph_number = int(position.paragraph_id.split('-p')[-1])
            paragraph = document.paragraphs[paragraph_number - 1]
            run = paragraph.add_run(f' [{marker_no}]')
            color = OxmlElement('w:color'); color.set(qn('w:val'), projection.marker_color if projection.marker_color != 'legacy-text-color' else '2563EB')
            run._r.get_or_add_rPr().append(color)
            run._r.set('{urn:nenolink:textmarker}marker-id', projection.finding_id)
            outcomes.append(ExportOutcome(projection.finding_id, 'EXPORTED', f'[{marker_no}]'))
            marker_no += 1
        except Exception as exc:
            outcomes.append(ExportOutcome(projection.finding_id, 'DIAGNOSTIC_ONLY', diagnostic=str(exc)))
    document.save(str(destination))
    return tuple(outcomes)
