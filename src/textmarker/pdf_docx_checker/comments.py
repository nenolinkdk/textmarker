from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
from docx.oxml.ns import qn

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
COMMENTS_TYPE='http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments'

def _w(tag): return f'{{{W}}}{tag}'

def add_missing_comments(path, findings, outcomes, locale='da', comment_mode='all', security_threshold='Mellem'):
    path=Path(path); source=ZipFile(path); names=source.namelist(); document=etree.fromstring(source.read('word/document.xml'))
    rels=etree.fromstring(source.read('word/_rels/document.xml.rels')); content=etree.fromstring(source.read('[Content_Types].xml'))
    existing=etree.fromstring(source.read('word/comments.xml')) if 'word/comments.xml' in names else etree.Element(_w('comments'),nsmap={'w':W})
    used={int(x.get(_w('id'))) for x in existing.findall(_w('comment')) if x.get(_w('id')) and x.get(_w('id')).lstrip('-').isdigit()}
    next_id=max(used,default=-1)+1; paragraphs=document.xpath('.//w:body/w:p',namespaces={'w':W}); added=[]
    texts={'da':('Mulig udeladelse fra PDF-side','Følgende tekst findes i PDF’en, men ikke i DOCX:','Kontrollér placeringen umiddelbart før det markerede afsnit.'),'en':('Possible omission from PDF page','The following text is present in the PDF but not in the DOCX:','Check the placement immediately before the marked paragraph.'),'fr':('Omission possible de la page PDF','Le texte suivant est présent dans le PDF mais pas dans le DOCX :','Vérifiez le texte immédiatement avant le paragraphe marqué.'),'sv':('Möjlig utelämning från PDF-sida','Följande text finns i PDF-filen men inte i DOCX-filen:','Kontrollera placeringen omedelbart före det markerade stycket.'),'nb':('Mulig utelatelse fra PDF-side','Følgende tekst finnes i PDF-en, men ikke i DOCX-filen:','Kontroller plasseringen rett før det markerte avsnittet.'),'de':('Mögliche Auslassung auf PDF-Seite','Der folgende Text steht in der PDF, aber nicht in der DOCX:','Prüfen Sie die Stelle unmittelbar vor dem markierten Absatz.')}
    heading, intro, advice=texts.get(locale,texts['da'])
    levels={'Lav': 0, 'Mellem': 1, 'Høj': 2}
    for finding in findings:
        outcome=outcomes.get(finding.finding_id,{})
        if comment_mode == 'none': continue
        if comment_mode == 'important' and levels.get(finding.confidence, 0) < levels.get(security_threshold, 1): continue
        if finding.category not in ('MISSING_TEXT','EXTRA_TEXT','CHANGED_TEXT','REPEATED_TEXT') or outcome.get('status') not in ('ANCHOR_MARKED','MARKED') or not finding.docx_paragraph: continue
        try: paragraph_no=int(str(outcome.get('location') or '').split()[-1])
        except ValueError: paragraph_no=finding.docx_paragraph
        if paragraph_no>len(paragraphs): continue
        p=paragraphs[paragraph_no-1]
        if finding.category=='EXTRA_TEXT':
            candidates=[part.strip() for part in reversed(finding.docx_excerpt.split('. ')) if part.strip()]
            for candidate_p in paragraphs[paragraph_no:]:
                if any(candidate in ''.join(candidate_p.itertext()) for candidate in candidates):
                    p=candidate_p; break
        run=p.find(_w('r'))
        if run is None: continue
        cid=next_id; next_id+=1; start=etree.Element(_w('commentRangeStart')); start.set(_w('id'),str(cid)); end=etree.Element(_w('commentRangeEnd')); end.set(_w('id'),str(cid)); ref=etree.Element(_w('r')); rpr=etree.SubElement(ref,_w('rPr')); style=etree.SubElement(rpr,_w('rStyle')); style.set(_w('val'),'CommentReference'); reference=etree.SubElement(ref,_w('commentReference')); reference.set(_w('id'),str(cid)); p.insert(p.index(run),start); p.insert(p.index(run)+1,end); p.insert(p.index(end)+1,ref)
        comment=etree.SubElement(existing,_w('comment')); comment.set(_w('id'),str(cid)); comment.set(_w('author'),'Nenolink Text Tools'); comment.set(_w('date'),'2026-01-01T00:00:00Z'); para=etree.SubElement(comment,_w('p')); text=etree.SubElement(etree.SubElement(para,_w('r')),_w('t'))
        prefix=f'[{finding.finding_id}] '
        if finding.category=='EXTRA_TEXT': text.text=prefix+'Mulig ekstra tekst fra PDF–DOCX-konverteringen. Denne tekst findes i DOCX, men blev ikke fundet i original-PDF’en. Kontrollér, om afsnittet skal slettes.'
        elif finding.category=='CHANGED_TEXT': text.text=prefix+f'Ændret tekst. PDF-side {finding.pdf_page}: sammenlign "{finding.pdf_excerpt}" med DOCX-teksten.'
        elif finding.category=='REPEATED_TEXT': text.text=prefix+f'Gentaget tekst. Kontrollér DOCX-afsnittet mod PDF-side {finding.pdf_page or "ukendt"} og fjern kun gentagelsen, hvis den er forkert.'
        else: text.text=prefix+f'{heading} {finding.pdf_page}\n\n{intro}\n\n"{finding.pdf_excerpt}"\n\n{advice}'
        added.append((finding.finding_id,cid))
    if not added: source.close(); return {}
    rel_ids={x.get('Id') for x in rels}; rid='rIdComments'; n=1
    while rid in rel_ids: n+=1; rid=f'rIdComments{n}'
    rel=etree.SubElement(rels,f'{{{PKG}}}Relationship'); rel.set('Id',rid); rel.set('Type',COMMENTS_TYPE); rel.set('Target','comments.xml')
    if not any(x.get('PartName')=='/word/comments.xml' for x in content):
        override=etree.SubElement(content,'{http://schemas.openxmlformats.org/package/2006/content-types}Override'); override.set('PartName','/word/comments.xml'); override.set('ContentType','application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml')
    payload={'word/document.xml':etree.tostring(document,xml_declaration=True,encoding='UTF-8',standalone='yes'),'word/_rels/document.xml.rels':etree.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone='yes'),'word/comments.xml':etree.tostring(existing,xml_declaration=True,encoding='UTF-8',standalone='yes'),'[Content_Types].xml':etree.tostring(content,xml_declaration=True,encoding='UTF-8',standalone='yes')}
    source.close(); tmp=NamedTemporaryFile(delete=False,suffix='.docx',dir=str(path.parent)); tmp.close()
    with ZipFile(tmp.name,'w',ZIP_DEFLATED) as target:
        with ZipFile(path) as original:
            for name in original.namelist(): target.writestr(name,payload.get(name,original.read(name)))
        if 'word/comments.xml' not in names: target.writestr('word/comments.xml',payload['word/comments.xml'])
    Path(tmp.name).replace(path); return dict(added)

def verify_comments(path, ids):
    if not ids: return True
    with ZipFile(path) as archive:
        if 'word/comments.xml' not in archive.namelist(): return False
        comments=etree.fromstring(archive.read('word/comments.xml')); document=etree.fromstring(archive.read('word/document.xml')); rels=etree.fromstring(archive.read('word/_rels/document.xml.rels'))
        present={x.get(_w('id')) for x in comments.findall(_w('comment'))}; refs={x.get(_w('id')) for x in document.xpath('.//w:commentReference',namespaces={'w':W})}; linked=any(x.get('Type')==COMMENTS_TYPE and x.get('Target')=='comments.xml' for x in rels)
        return linked and all(str(cid) in present and str(cid) in refs for cid in ids.values())
