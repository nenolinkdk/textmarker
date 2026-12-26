"""Minimal E.7.2 adapter from resolved projections to the existing DOCX writer."""
from dataclasses import dataclass
from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from copy import deepcopy
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import NamedTemporaryFile
from lxml import etree

from .position_resolver import ResolvedPosition, ResolverState
from .projection import ProjectedFinding, STRUCTURAL_GREEN


@dataclass(frozen=True)
class ExportOutcome:
    finding_id: str
    status: str
    marker: str | None = None
    diagnostic: str = ''


def export_resolved_markers(source, destination, projections: tuple[ProjectedFinding, ...], positions: dict[str, ResolvedPosition], markup_mode='comments'):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Outputfilen må være separat fra originalen.')
    outcomes = []
    for projection in projections:
        position = positions.get(projection.finding_id)
        if position is None or position.state != ResolverState.RESOLVED:
            outcomes.append(ExportOutcome(projection.finding_id, 'DIAGNOSTIC_ONLY', diagnostic='Positionen er ikke RESOLVED.'))
    accepted = [projection for projection in projections if positions.get(projection.finding_id) and positions[projection.finding_id].state == ResolverState.RESOLVED]
    copy2(source, destination); document = Document(str(destination))
    marker_no = 1; comment_records = []
    for projection in accepted:
        position = positions[projection.finding_id]
        try:
            paragraph_number = int(position.paragraph_id.split('-p')[-1])
            paragraph = document.paragraphs[paragraph_number - 1]
            last_run_id, _, local_end = position.run_spans[-1]
            run_index = int(last_run_id.rsplit('-r', 1)[1]) if '-r' in last_run_id and last_run_id.rsplit('-r', 1)[1].isdigit() else None
            if run_index is not None and run_index >= len(paragraph.runs): run_index = None
            if run_index is None:
                run_index = next((index for index, run in enumerate(paragraph.runs) if run.text and run.text.endswith(position.text[-min(len(position.text), len(run.text)): ])), None)
            if run_index is None: raise ValueError('Verificeret run kan ikke genfindes i DOCX-XML.')
            source_run = paragraph.runs[run_index]
            if local_end > len(source_run.text): raise ValueError('Run-karakteroffset ligger uden for run-teksten.')
            anchor = source_run._r
            if local_end < len(source_run.text):
                original_text = source_run.text
                remainder = deepcopy(source_run._r); source_run.text = source_run.text[:local_end]
                for attr in list(remainder.attrib):
                    if str(attr).endswith('marker-id'):
                        del remainder.attrib[attr]
                remainder_text = remainder.find('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')
                if remainder_text is not None: remainder_text.text = original_text[local_end:]
                paragraph._p.insert(paragraph._p.index(source_run._r) + 1, remainder)
                anchor = remainder
            visible = markup_mode in ('color', 'color_comments', 'numbers_comments')
            run = paragraph.add_run(f' [{marker_no}]' if visible else '')
            color = OxmlElement('w:color'); color.set(qn('w:val'), projection.marker_color if projection.marker_color != 'legacy-text-color' else '2563EB')
            if visible:
                run._r.get_or_add_rPr().append(color)
            run._r.set('{urn:nenolink:textmarker}marker-id', projection.finding_id)
            paragraph._p.remove(run._r)
            paragraph._p.insert(paragraph._p.index(anchor) + 1, run._r)
            outcomes.append(ExportOutcome(projection.finding_id, 'EXPORTED', f'[{marker_no}]'))
            comment_records.append((projection.finding_id, projection.comment_text, run._r))
            marker_no += 1
        except Exception as exc:
            outcomes.append(ExportOutcome(projection.finding_id, 'DIAGNOSTIC_ONLY', diagnostic=str(exc)))
    document.save(str(destination))
    _add_native_comments(destination, comment_records)
    _validate_output(destination, len([outcome for outcome in outcomes if outcome.status == 'EXPORTED']))
    return tuple(outcomes)


def _add_native_comments(path, records):
    if not records: return
    W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'; REL = 'http://schemas.openxmlformats.org/package/2006/relationships'; CTYPE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments'
    q = lambda name: f'{{{W}}}{name}'
    with ZipFile(path) as source:
        names = source.namelist(); document = etree.fromstring(source.read('word/document.xml')); rels = etree.fromstring(source.read('word/_rels/document.xml.rels')); types = etree.fromstring(source.read('[Content_Types].xml'))
        comments = etree.Element(q('comments'), nsmap={'w': W}); used = set(); next_id = 0
        for finding_id, text, marker in records:
            cid = str(next_id); next_id += 1; start = etree.Element(q('commentRangeStart')); start.set(q('id'), cid); end = etree.Element(q('commentRangeEnd')); end.set(q('id'), cid)
            marker_parent = marker.getparent(); marker_index = marker_parent.index(marker); marker_parent.insert(marker_index, start); marker_parent.insert(marker_index + 2, end)
            ref = etree.Element(q('r')); ref_rpr = etree.SubElement(ref, q('rPr')); style = etree.SubElement(ref_rpr, q('rStyle')); style.set(q('val'), 'CommentReference'); reference = etree.SubElement(ref, q('commentReference')); reference.set(q('id'), cid); marker_parent.insert(marker_parent.index(end) + 1, ref)
            comment = etree.SubElement(comments, q('comment')); comment.set(q('id'), cid); comment.set(q('author'), 'Nenolink Text Tools'); paragraph = etree.SubElement(comment, q('p')); run = etree.SubElement(paragraph, q('r')); node = etree.SubElement(run, q('t')); node.text = f'[{finding_id}] {text}'
        rid = 'rIdComments'; existing = {node.get('Id') for node in rels}; suffix = 1
        while rid in existing: suffix += 1; rid = f'rIdComments{suffix}'
        rel = etree.SubElement(rels, f'{{{REL}}}Relationship'); rel.set('Id', rid); rel.set('Type', CTYPE); rel.set('Target', 'comments.xml')
        override = etree.SubElement(types, '{http://schemas.openxmlformats.org/package/2006/content-types}Override'); override.set('PartName', '/word/comments.xml'); override.set('ContentType', 'application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml')
        payload = {'word/document.xml': etree.tostring(document, xml_declaration=True, encoding='UTF-8', standalone='yes'), 'word/_rels/document.xml.rels': etree.tostring(rels, xml_declaration=True, encoding='UTF-8', standalone='yes'), '[Content_Types].xml': etree.tostring(types, xml_declaration=True, encoding='UTF-8', standalone='yes'), 'word/comments.xml': etree.tostring(comments, xml_declaration=True, encoding='UTF-8', standalone='yes')}
    temp = NamedTemporaryFile(delete=False, suffix='.docx', dir=str(path.parent)); temp.close()
    with ZipFile(temp.name, 'w', ZIP_DEFLATED) as target:
        with ZipFile(path) as source:
            for name in source.namelist(): target.writestr(name, payload.get(name, source.read(name)))
        target.writestr('word/comments.xml', payload['word/comments.xml'])
    Path(temp.name).replace(path)


def _validate_output(path, expected_markers):
    with ZipFile(path) as archive:
        root = etree.fromstring(archive.read('word/document.xml')); ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        actual = root.xpath('.//*[@*[local-name()="marker-id"]]')
        comments = etree.fromstring(archive.read('word/comments.xml')) if 'word/comments.xml' in archive.namelist() else None
        if len(actual) != expected_markers or comments is None or len(comments.xpath('.//w:comment', namespaces=ns)) != expected_markers:
            raise ValueError('DOCX-outputkontrol fejlede: markører og kommentarer stemmer ikke.')
