from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from zipfile import ZipFile
from lxml import etree
from .comments import add_missing_comments, verify_comments
from .color_engine import highlight_run, WORD_HIGHLIGHT

COLORS = {'MISSING_TEXT':'FF99CC','CHANGED_TEXT':'F4B183','EXTRA_TEXT':'FFF2CC','REPEATED_TEXT':'D9B3FF','UNCERTAIN':'9DC3E6'}
NOT_CREATED='NOT_CREATED'; MARKED='MARKED'; ANCHOR_MARKED='ANCHOR_MARKED'; ANCHOR_COMMENTED='ANCHOR_COMMENTED'; MANUAL_REVIEW='MANUAL_REVIEW'; FAILED='FAILED'

def _highlight(run, color):
    # Use stable Word highlight names for permanent visible marking.
    category = next((key for key, value in COLORS.items() if value == color), 'EXTRA_TEXT')
    highlight_run(run, WORD_HIGHLIGHT.get(category, 'yellow'))

def create_marked_docx(source, destination, findings):
    outcomes = create_marked_docx_with_status(source, destination, findings)
    return [finding_id for finding_id, outcome in outcomes.items() if outcome['status'] in (MARKED, ANCHOR_MARKED)]

def create_marked_docx_with_status(source, destination, findings):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Markeret DOCX skal gemmes som en ny fil.')
    copy2(source, destination); doc=Document(str(destination)); outcomes={f.finding_id:{'status':NOT_CREATED,'color':None,'highlight':None,'run_index':None,'overlap_priority':{'MISSING_TEXT':40,'CHANGED_TEXT':30,'EXTRA_TEXT':20,'REPEATED_TEXT':10}.get(f.category,0),'location':f'DOCX-afsnit {f.docx_paragraph}' if f.docx_paragraph else None,'reason':''} for f in findings}; used_runs=set()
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
        for run_index, run in enumerate(paragraph.runs):
            if any(candidate and candidate in run.text for candidate in needles) and run._r not in used_runs:
                _highlight(run,color); used_runs.add(run._r); hit=True
                outcomes[finding.finding_id].update(run_index=run_index, highlight=WORD_HIGHLIGHT.get(finding.category, 'yellow'))
        # Alignment can associate an extra sentence with the preceding
        # repeated paragraph. Search the following paragraphs for the exact
        # extra passage before falling back to a broad paragraph anchor.
        if not hit and finding.category == 'EXTRA_TEXT':
            for candidate_paragraph in doc.paragraphs[para:]:
                for run_index, run in enumerate(candidate_paragraph.runs):
                    if any(candidate and candidate in run.text for candidate in needles) and run._r not in used_runs:
                        _highlight(run, color); used_runs.add(run._r); hit=True
                        outcomes[finding.finding_id].update(location=f'DOCX-afsnit {doc.paragraphs.index(candidate_paragraph)+1}', run_index=run_index, highlight=WORD_HIGHLIGHT.get(finding.category, 'yellow'))
                        break
                if hit: break
        if not hit and finding.category in ('MISSING_TEXT','EXTRA_TEXT','REPEATED_TEXT') and paragraph.runs:
            run=paragraph.runs[0]
            if run._r not in used_runs:
                _highlight(run, color); used_runs.add(run._r); hit=True
                outcomes[finding.finding_id].update(run_index=0, highlight=WORD_HIGHLIGHT.get(finding.category, 'yellow'))
        if hit:
            outcomes[finding.finding_id].update(status=ANCHOR_MARKED if finding.category=='MISSING_TEXT' else MARKED,color=color)
        else:
            outcomes[finding.finding_id].update(status=MANUAL_REVIEW,reason='Overlap: højere prioriteret fund beholdt synlig farve; dette fund er bevaret i rapporten og kræver manuel kontrol.')
    doc.save(str(destination))
    try:
        with ZipFile(destination) as archive:
            xml=etree.fromstring(archive.read('word/document.xml'))
            colors={node.get(qn('w:fill')) for node in xml.xpath('.//w:shd',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})}
            highlights={node.get(qn('w:val')) for node in xml.xpath('.//w:highlight',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})}
            for outcome in outcomes.values():
                if outcome['status'] not in (MARKED,ANCHOR_MARKED) or outcome.get('run_index') is None:
                    continue
                try:
                    para_no=int(str(outcome['location']).split()[-1])
                    run=xml.xpath('.//w:body/w:p',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})[para_no-1].xpath('./w:r',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})[outcome['run_index']]
                    actual=run.xpath('./w:rPr/w:highlight/@w:val',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})
                except (ValueError, IndexError):
                    actual=[]
                if actual != [outcome.get('highlight')]:
                    outcome.update(status=FAILED,reason=f"Forventede {outcome.get('highlight')} på run {outcome['run_index']}, fandt {actual or 'ingen farve'}.")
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
