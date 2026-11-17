"""Safe correction-version notes and cleanup for PDF/DOCX findings."""
from pathlib import Path
from shutil import copy2
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from .marking import create_marked_docx_with_status
from .color_engine import QC_NS

def _note_text(f):
    if f.category == 'MISSING_TEXT':
        return f'[KONTROL {f.finding_id}: Mulig udeladelse. PDF-side {f.pdf_page}: "{f.pdf_excerpt}"]'
    if f.category == 'CHANGED_TEXT': return f'[KONTROL {f.finding_id}: Ændret tekst. Sammenlign med PDF-side {f.pdf_page}.]'
    if f.category == 'EXTRA_TEXT': return f'[KONTROL {f.finding_id}: Ekstra tekst. Findes ikke i original-PDF\'en.]'
    return f'[KONTROL {f.finding_id}: Gentaget tekst. Kontrollér mod original-PDF\'en.]'

def create_correction_version(source, destination, findings):
    destination=Path(destination); source=Path(source)
    if source.resolve()==destination.resolve(): raise ValueError('Retteversionen skal være en ny fil.')
    outcomes=create_marked_docx_with_status(source,destination,findings)
    doc=Document(str(destination)); next_id=1000
    for finding in findings:
        p=doc.add_paragraph(); p.style='Caption' if 'Caption' in [s.name for s in doc.styles] else doc.styles['Normal']
        start=OxmlElement('w:bookmarkStart'); start.set(qn('w:id'),str(next_id)); start.set(qn('w:name'),f'QC_NOTE_{finding.finding_id}'); end=OxmlElement('w:bookmarkEnd'); end.set(qn('w:id'),str(next_id)); next_id+=1
        run=p.add_run(_note_text(finding)); run._r.set(f'{{{QC_NS}}}generated','1'); p._p.insert(0,start); p._p.append(end)
    doc.save(str(destination)); return outcomes

def create_clean_docx(correction_source, destination):
    source=Path(correction_source); destination=Path(destination)
    if source.resolve()==destination.resolve(): raise ValueError('Den rene DOCX skal være en ny fil.')
    doc=Document(str(source)); removed=0
    for p in list(doc.paragraphs):
        starts=p._p.xpath('.//w:bookmarkStart')
        if any(s.get(qn('w:name'),'').startswith('QC_NOTE_') for s in starts):
            p._element.getparent().remove(p._element); removed+=1
    for rpr in doc.element.body.xpath('.//w:rPr'):
        if rpr.get(f'{{{QC_NS}}}generated')=='1':
            for child in list(rpr):
                if child.tag in (qn('w:highlight'),qn('w:shd')): rpr.remove(child)
    if any(p._p.xpath('.//w:bookmarkStart[starts-with(@w:name,"QC_NOTE_")]') for p in doc.paragraphs):
        raise ValueError('Kunne ikke identificere alle Quality Checker-kontrolnoter sikkert.')
    doc.save(str(destination)); return removed
