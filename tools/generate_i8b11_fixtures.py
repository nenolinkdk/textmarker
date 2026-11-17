from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
from docx import Document
from textmarker.pdf_docx_checker.color_engine import highlight_run, WORD_HIGHLIGHT

OUT=Path('artifacts/i8b11_color_tests'); OUT.mkdir(parents=True, exist_ok=True)
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; PKG='http://schemas.openxmlformats.org/package/2006/relationships'; R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def w(x): return f'{{{W}}}{x}'
colors=('FF99CC','F4B183','FFF2CC','D9B3FF'); texts=('TEST PINK','TEST ORANGE','TEST GUL','TEST LILLA')
def base(path):
    d=Document()
    for text, color in zip(texts, colors):
        p=d.add_paragraph(text); highlight_run(p.runs[0], WORD_HIGHLIGHT[('MISSING_TEXT','CHANGED_TEXT','EXTRA_TEXT','REPEATED_TEXT')[len(d.paragraphs)-1]])
    d.save(path)
def comments(path):
    with ZipFile(path) as z: files={n:z.read(n) for n in z.namelist()}
    doc=etree.fromstring(files['word/document.xml']); rels=etree.fromstring(files['word/_rels/document.xml.rels']); types=etree.fromstring(files['[Content_Types].xml'])
    cs=etree.Element(w('comments'),nsmap={'w':W})
    for i,p in enumerate(doc.xpath('.//w:body/w:p',namespaces={'w':W})):
        run=p.find(w('r')); start=etree.Element(w('commentRangeStart')); start.set(w('id'),str(i)); end=etree.Element(w('commentRangeEnd')); end.set(w('id'),str(i)); ref=etree.Element(w('r')); rp=etree.SubElement(ref,w('rPr')); st=etree.SubElement(rp,w('rStyle')); st.set(w('val'),'CommentReference'); rr=etree.SubElement(ref,w('commentReference')); rr.set(w('id'),str(i)); p.insert(p.index(run),start); p.insert(p.index(run)+2,end); p.insert(p.index(end)+1,ref)
        c=etree.SubElement(cs,w('comment')); c.set(w('id'),str(i)); c.set(w('author'),'I.8B11 test'); cp=etree.SubElement(c,w('p')); t=etree.SubElement(etree.SubElement(cp,w('r')),w('t')); t.text=f'Farvetest {texts[i]}'
    rel=etree.SubElement(rels,f'{{{PKG}}}Relationship'); rel.set('Id','rIdI8B11Comments'); rel.set('Type',f'{R}/comments'); rel.set('Target','comments.xml')
    ov=etree.SubElement(types,'{http://schemas.openxmlformats.org/package/2006/content-types}Override'); ov.set('PartName','/word/comments.xml'); ov.set('ContentType','application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml')
    files['word/document.xml']=etree.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone='yes'); files['word/_rels/document.xml.rels']=etree.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone='yes'); files['[Content_Types].xml']=etree.tostring(types,xml_declaration=True,encoding='UTF-8',standalone='yes'); files['word/comments.xml']=etree.tostring(cs,xml_declaration=True,encoding='UTF-8',standalone='yes')
    tmp=path.with_suffix('.tmp.docx')
    with ZipFile(tmp,'w',ZIP_DEFLATED) as z:
        for n,b in files.items(): z.writestr(n,b)
    tmp.replace(path)
base(OUT/'I8B11-A-colors-only.docx'); base(OUT/'I8B11-B-colors-and-comments.docx'); comments(OUT/'I8B11-B-colors-and-comments.docx')
from textmarker.pdf_docx_checker.extract import extract_pdf, extract_docx
from textmarker.pdf_docx_checker.analyzer import analyze_documents
from textmarker.pdf_docx_checker.marking import create_marked_docx_with_status
root=Path('data/pdf_docx_examples')
findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'), extract_docx(root/'pdf_docx_example_converted.docx'))
create_marked_docx_with_status(root/'pdf_docx_example_converted.docx', OUT/'I8B11-C-existing-example.docx', findings)
