from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

COLORS = {'MISSING_TEXT':'FF6666','CHANGED_TEXT':'F4B183','EXTRA_TEXT':'FFF2CC','REPEATED_TEXT':'D9B3FF','UNCERTAIN':'9DC3E6'}

def _highlight(run, color):
    props = run._r.get_or_add_rPr()
    for tag in ('w:highlight','w:shd'):
        old = props.find(qn(tag))
        if old is not None: props.remove(old)
    # w:highlight accepts only named Word colors.  Use the OOXML shading
    # element for the six-digit pastel colors used by the UI.
    node = OxmlElement('w:shd'); node.set(qn('w:val'), 'clear'); node.set(qn('w:color'), 'auto'); node.set(qn('w:fill'), color); props.append(node)

def create_marked_docx(source, destination, findings):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Markeret DOCX skal gemmes som en ny fil.')
    copy2(source, destination); doc=Document(str(destination)); marked=[]
    for finding in findings:
        para = finding.docx_paragraph
        if not para or not (1 <= para <= len(doc.paragraphs)): continue
        if finding.category in ('MISSING_TEXT',) and not finding.docx_excerpt: continue
        paragraph=doc.paragraphs[para-1]; needle=finding.docx_excerpt.strip()
        color=COLORS.get(finding.category, COLORS['UNCERTAIN'])
        hit=False
        for run in paragraph.runs:
            if needle and needle in run.text: _highlight(run,color); hit=True
        if not hit and finding.category in ('EXTRA_TEXT','REPEATED_TEXT') and paragraph.runs:
            _highlight(paragraph.runs[0], color); hit=True
        if hit: marked.append(finding.finding_id)
    doc.save(str(destination)); return marked
