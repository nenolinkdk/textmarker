from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from zipfile import ZipFile
from lxml import etree
import hashlib, json
from datetime import datetime, timezone
from .comments import add_missing_comments, verify_comments
from .color_engine import highlight_run, WORD_HIGHLIGHT

COLORS = {'MISSING_TEXT':'FF99CC','CHANGED_TEXT':'F4B183','EXTRA_TEXT':'FFF2CC','REPEATED_TEXT':'D9B3FF','UNCERTAIN':'9DC3E6'}
MARKER_COLORS = {'MISSING_TEXT':'FF00FF','CHANGED_TEXT':'2563EB','EXTRA_TEXT':'D97706','REPEATED_TEXT':'9333EA'}
NOT_CREATED='NOT_CREATED'; MARKED='MARKED'; ANCHOR_MARKED='ANCHOR_MARKED'; ANCHOR_COMMENTED='ANCHOR_COMMENTED'; MANUAL_REVIEW='MANUAL_REVIEW'; FAILED='FAILED'

def _highlight(run, color):
    # I.8B21 standard: original text is never newly highlighted. The legacy
    # function remains as an isolated compatibility hook only.
    return None

def create_marked_docx(source, destination, findings):
    outcomes = create_marked_docx_with_status(source, destination, findings)
    return [finding_id for finding_id, outcome in outcomes.items() if outcome['status'] in (MARKED, ANCHOR_MARKED)]

def create_marked_docx_with_status(source, destination, findings, include_comments=True, comment_mode=None, security_threshold='Mellem'):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Markeret DOCX skal gemmes som en ny fil.')
    copy2(source, destination); doc=Document(str(destination)); outcomes={f.finding_id:{'phase':'ANALYZED','status':NOT_CREATED,'color':None,'highlight':None,'run_index':None,'overlap_priority':{'MISSING_TEXT':40,'CHANGED_TEXT':30,'EXTRA_TEXT':20,'REPEATED_TEXT':10}.get(f.category,0),'location':f'DOCX-afsnit {f.docx_paragraph}' if f.docx_paragraph else None,'reason':''} for f in findings}; used_runs=set()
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
            if any(candidate and candidate in run.text for candidate in needles):
                used_runs.add(run._r); hit=True
                outcomes[finding.finding_id].update(run_index=run_index)
        # Alignment can associate an extra sentence with the preceding
        # repeated paragraph. Search the following paragraphs for the exact
        # extra passage before falling back to a broad paragraph anchor.
        if not hit and finding.category == 'EXTRA_TEXT':
            for candidate_paragraph in doc.paragraphs[para:]:
                for run_index, run in enumerate(candidate_paragraph.runs):
                    if any(candidate and candidate in run.text for candidate in needles):
                        used_runs.add(run._r); hit=True
                        outcomes[finding.finding_id].update(location=f'DOCX-afsnit {doc.paragraphs.index(candidate_paragraph)+1}', run_index=run_index)
                        break
                if hit: break
        if not hit and finding.category in ('MISSING_TEXT','EXTRA_TEXT','REPEATED_TEXT') and paragraph.runs:
            run=paragraph.runs[0]
            hit=True
            outcomes[finding.finding_id].update(run_index=0)
        if hit:
            outcomes[finding.finding_id].update(status=ANCHOR_MARKED if finding.category=='MISSING_TEXT' else MARKED,color=color)
        else:
            outcomes[finding.finding_id].update(status=MANUAL_REVIEW,reason='Overlap: højere prioriteret fund beholdt synlig farve; dette fund er bevaret i rapporten og kræver manuel kontrol.')
    doc.save(str(destination))
    for outcome in outcomes.values():
        if outcome['status'] in (MARKED, ANCHOR_MARKED): outcome['phase']='COLORED'
    try:
        with ZipFile(destination) as archive:
            xml=etree.fromstring(archive.read('word/document.xml'))
            colors={node.get(qn('w:fill')) for node in xml.xpath('.//w:shd',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})}
            highlights={node.get(qn('w:val')) for node in xml.xpath('.//w:highlight',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})}
            for outcome in outcomes.values():
                if outcome['status'] not in (MARKED,ANCHOR_MARKED) or not outcome.get('highlight') or outcome.get('run_index') is None:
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
        if not include_comments: raise StopIteration
        comments=add_missing_comments(destination, findings, outcomes, comment_mode=comment_mode or 'all', security_threshold=security_threshold)
        if comments and verify_comments(destination, comments):
            for finding_id, comment_id in comments.items(): outcomes[finding_id].update(status=ANCHOR_COMMENTED, comment_id=str(comment_id), color=outcomes[finding_id].get('color') or COLORS['MISSING_TEXT'])
        elif comments:
            for finding_id in comments: outcomes[finding_id].update(status=ANCHOR_MARKED, reason='Pink anker oprettet, men Word-kommentar kunne ikke verificeres.')
    except StopIteration:
        pass
    except Exception as exc:
        for outcome in outcomes.values():
            if outcome['status']==ANCHOR_MARKED: outcome.update(status=ANCHOR_MARKED,reason=f'Pink anker oprettet uden kommentar: {exc}')
    # Comments are now present. Re-open the final OOXML-backed document and
    # apply highlights last, so comment anchors cannot influence formatting.
    try:
        final_doc=Document(str(destination))
        for finding in findings:
            outcome=outcomes[finding.finding_id]
            if outcome['status'] not in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED) or not finding.docx_paragraph:
                continue
            para_no=int(str(outcome['location']).split()[-1]) if outcome.get('location') else finding.docx_paragraph
            if not (1 <= para_no <= len(final_doc.paragraphs)): continue
            paragraph=final_doc.paragraphs[para_no-1]
            needles=[finding.docx_excerpt.strip()] if finding.docx_excerpt.strip() else []
            if finding.category=='EXTRA_TEXT': needles += [p.strip() for p in reversed(finding.docx_excerpt.split('. ')) if p.strip()]
            matched=False
            for run in paragraph.runs:
                if (not needles and finding.category=='MISSING_TEXT' and not matched) or any(n and n in run.text for n in needles):
                    _highlight(run, COLORS.get(finding.category, COLORS['UNCERTAIN'])); matched=True; break
            if matched: outcome['phase']='COLORED'
        final_doc.save(str(destination))
    except Exception as exc:
        for outcome in outcomes.values():
            if outcome['status'] in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED): outcome.update(phase='ERROR',status=FAILED,reason=f'Farvefasen efter kommentarer fejlede: {exc}')
    # COLORED_MARKERS: append a separate, short run without modifying the
    # original text run or its formatting.
    try:
        marker_doc=Document(str(destination)); marker_no=1
        for finding in findings:
            outcome=outcomes[finding.finding_id]
            if outcome['status'] not in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED) or finding.category not in MARKER_COLORS: continue
            try: para_no=int(str(outcome.get('location') or '').split()[-1])
            except ValueError: para_no=finding.docx_paragraph
            if not para_no or not (1 <= para_no <= len(marker_doc.paragraphs)): continue
            run=marker_doc.paragraphs[para_no-1].add_run(f' [{marker_no}]'); marker_no += 1
            props=run._r.get_or_add_rPr(); color=OxmlElement('w:color'); color.set(qn('w:val'),MARKER_COLORS[finding.category]); props.append(color); run.bold=True
            run._r.set('{urn:nenolink:textmarker}marker-id', finding.finding_id)
            outcome.update(marker=f'[{marker_no-1}]', marker_color=MARKER_COLORS[finding.category])
        marker_doc.save(str(destination))
    except Exception as exc:
        for outcome in outcomes.values():
            if outcome['status'] in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED): outcome.update(reason=f'Kontrolmærke kunne ikke oprettes: {exc}')
    # Do not report a successful export unless the generated package contains
    # the same number of numbered marker runs as findings accepted for export.
    try:
        with ZipFile(destination) as archive:
            xml = etree.fromstring(archive.read('word/document.xml'))
            marker_ids = xml.xpath('.//*[@*[local-name()="marker-id"]]')
            expected = [o for o in outcomes.values() if o['status'] in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED)]
            if len(marker_ids) != len(expected):
                for outcome in expected:
                    outcome.update(status=FAILED, reason=f'Outputkontrol fandt {len(marker_ids)} kontrolmærker for {len(expected)} godkendte fund.')
    except Exception as exc:
        for outcome in outcomes.values():
            if outcome['status'] in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED):
                outcome.update(status=FAILED, reason=f'Outputkontrol fejlede: {exc}')
    for outcome in outcomes.values():
        if outcome['phase']=='COLORED' or outcome['status']==ANCHOR_COMMENTED: outcome['phase']='VERIFIED'
    # Keep a sidecar diagnostic next to the exact output opened by the GUI.
    try:
        payload=destination.read_bytes()
        with ZipFile(destination) as archive:
            root=etree.fromstring(archive.read('word/document.xml'))
            ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            actual=[{'text':''.join(run.xpath('.//w:t/text()',namespaces=ns)), 'highlight':run.xpath('./w:rPr/w:highlight/@w:val',namespaces=ns), 'paragraph':i+1, 'run':j} for i,p in enumerate(root.xpath('.//w:body/w:p',namespaces=ns)) for j,run in enumerate(p.xpath('./w:r',namespaces=ns)) if run.xpath('./w:rPr/w:highlight',namespaces=ns)]
            comments_count=len(etree.fromstring(archive.read('word/comments.xml')).xpath('.//w:comment',namespaces=ns)) if 'word/comments.xml' in archive.namelist() else 0
        diagnostics={'generated_at':datetime.now(timezone.utc).isoformat(),'source_docx':str(source.resolve()),'output_docx':str(destination.resolve()),'output_sha256':hashlib.sha256(payload).hexdigest(),'finding_count':len(findings),'highlighted_segments':len(actual),'word_comments':comments_count,'findings':outcomes,'actual_highlights':actual}
        destination.with_suffix('.diagnosis.json').write_text(json.dumps(diagnostics,ensure_ascii=False,indent=2),encoding='utf-8')
    except Exception:
        pass
    create_marked_docx_with_status.last_outcomes = outcomes
    return outcomes
