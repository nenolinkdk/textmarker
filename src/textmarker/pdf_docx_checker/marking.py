from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from zipfile import ZipFile
from lxml import etree
from .comments import add_missing_comments, verify_comments

COLORS = {'MISSING_TEXT':'FF99CC','CHANGED_TEXT':'F4B183','EXTRA_TEXT':'FFF2CC','REPEATED_TEXT':'D9B3FF','UNCERTAIN':'9DC3E6'}
NOT_CREATED='NOT_CREATED'; MARKED='MARKED'; ANCHOR_MARKED='ANCHOR_MARKED'; ANCHOR_COMMENTED='ANCHOR_COMMENTED'; MANUAL_REVIEW='MANUAL_REVIEW'; FAILED='FAILED'

def _highlight(run, color):
    props = run._r.get_or_add_rPr()
    for tag in ('w:highlight','w:shd'):
        old = props.find(qn(tag))
        if old is not None: props.remove(old)
    # w:highlight accepts only named Word colors.  Use the OOXML shading
    # element for the six-digit pastel colors used by the UI.
    # `clear` with an explicit fill is the Word-compatible shading form used
    # by the last visually working implementation.  The fill is retained on
    # the run itself when comment range markers are added later.
    node = OxmlElement('w:shd'); node.set(qn('w:val'), 'clear'); node.set(qn('w:color'), 'auto'); node.set(qn('w:fill'), color); props.append(node)

def create_marked_docx(source, destination, findings):
    outcomes = create_marked_docx_with_status(source, destination, findings)
    return [finding_id for finding_id, outcome in outcomes.items() if outcome['status'] in (MARKED, ANCHOR_MARKED)]

def create_marked_docx_with_status(source, destination, findings):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Markeret DOCX skal gemmes som en ny fil.')
    copy2(source, destination); doc=Document(str(destination)); outcomes={f.finding_id:{'status':NOT_CREATED,'color':None,'location':f'DOCX-afsnit {f.docx_paragraph}' if f.docx_paragraph else None,'reason':''} for f in findings}; used_runs=set()
    for finding in findings:
        para = finding.docx_paragraph
        if not para or not (1 <= para <= len(doc.paragraphs)):
            outcomes[finding.finding_id].update(status=MANUAL_REVIEW,reason='Intet sikkert DOCX-anker.')
            continue
        if finding.category == 'MISSING_TEXT' and not finding.docx_paragraph:
            outcomes[finding.finding_id].update(status=MANUAL_REVIEW,reason='Intet sikkert efterfølgende DOCX-afsnit.')
            continue
        paragraph=doc.paragraphs[para-1]; needle=finding.docx_excerpt.strip()
        # EXTRA_TEXT findings can share a paragraph with a repeated passage.
        # Prefer the most specific sentence so the yellow shading lands on
        # the extra conversion text rather than on the overlapping passage.
        needles=[needle]
        if finding.category == 'EXTRA_TEXT' and needle:
            needles.extend(part.strip() for part in reversed(needle.split('. ')) if part.strip() and part.strip() != needle)
        color=COLORS.get(finding.category, COLORS['UNCERTAIN'])
        hit=False
        for run in paragraph.runs:
            if any(candidate and candidate in run.text for candidate in needles) and run._r not in used_runs: _highlight(run,color); used_runs.add(run._r); hit=True
        # Alignment can associate an extra sentence with the preceding
        # repeated paragraph. Search the following paragraphs for the exact
        # extra passage before falling back to a broad paragraph anchor.
        if not hit and finding.category == 'EXTRA_TEXT':
            for candidate_paragraph in doc.paragraphs[para:]:
                for run in candidate_paragraph.runs:
                    if any(candidate and candidate in run.text for candidate in needles) and run._r not in used_runs:
                        _highlight(run, color); used_runs.add(run._r); hit=True
                        outcomes[finding.finding_id]['location'] = f'DOCX-afsnit {doc.paragraphs.index(candidate_paragraph)+1}'
                        break
                if hit: break
        if not hit and finding.category in ('MISSING_TEXT','EXTRA_TEXT','REPEATED_TEXT') and paragraph.runs:
            run=paragraph.runs[0]
            if run._r not in used_runs: _highlight(run, color); used_runs.add(run._r); hit=True
        if hit:
            outcomes[finding.finding_id].update(status=ANCHOR_MARKED if finding.category=='MISSING_TEXT' else MARKED,color=color)
        else:
            outcomes[finding.finding_id].update(status=MANUAL_REVIEW,reason='Teksten kunne ikke markeres uden at overskrive et andet fund.')
    doc.save(str(destination))
    try:
        with ZipFile(destination) as archive:
            xml=etree.fromstring(archive.read('word/document.xml'))
            colors={node.get(qn('w:fill')) for node in xml.xpath('.//w:shd',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})}
            for outcome in outcomes.values():
                if outcome['status'] in (MARKED,ANCHOR_MARKED) and outcome['color'] not in colors:
                    outcome.update(status=FAILED,reason='Den forventede OOXML-farve blev ikke fundet ved genåbning.')
    except Exception as exc:
        for outcome in outcomes.values():
            if outcome['status'] in (MARKED,ANCHOR_MARKED): outcome.update(status=FAILED,reason=f'OOXML-kontrol fejlede: {exc}')
    try:
        comments=add_missing_comments(destination, findings, outcomes)
        if comments and verify_comments(destination, comments):
            for finding_id in comments: outcomes[finding_id].update(status=ANCHOR_COMMENTED, color=outcomes[finding_id].get('color') or COLORS['MISSING_TEXT'])
        elif comments:
            for finding_id in comments: outcomes[finding_id].update(status=ANCHOR_MARKED, reason='Pink anker oprettet, men Word-kommentar kunne ikke verificeres.')
    except Exception as exc:
        for outcome in outcomes.values():
            if outcome['status']==ANCHOR_MARKED: outcome.update(status=ANCHOR_MARKED,reason=f'Pink anker oprettet uden kommentar: {exc}')
    create_marked_docx_with_status.last_outcomes = outcomes
    return outcomes
