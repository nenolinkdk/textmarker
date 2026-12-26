from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from textmarker.docx.paragraph_diagnosis import diagnose_paragraphs, write_html_report

def test_paragraph_diagnosis_and_external_report(tmp_path):
    source=tmp_path/'a.docx'; d=Document(); p=d.add_paragraph('Problem paragraph'); ind=OxmlElement('w:ind'); ind.set(qn('w:right'),'5016'); p._p.get_or_add_pPr().append(ind); d.save(source)
    findings=diagnose_paragraphs(source); assert len(findings)==1 and findings[0].right_indent_twips==5016
    report=tmp_path/'report.html'; write_html_report(findings,report); assert 'Problem paragraph' in report.read_text(encoding='utf-8')
