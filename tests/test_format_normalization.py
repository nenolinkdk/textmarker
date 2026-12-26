from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from textmarker.docx.format_normalization import analyze_direct_right_indent, normalize_direct_right_indent

def _doc(path):
    d=Document(); p=d.add_paragraph('Normal text'); q=d.add_paragraph('Problem text'); ind=OxmlElement('w:ind'); ind.set(qn('w:right'),'5016'); q._p.get_or_add_pPr().append(ind); d.add_paragraph('List item'); d.save(path)

def test_selective_right_indent_normalization_preserves_text_and_original(tmp_path):
    source=tmp_path/'source.docx'; output=tmp_path/'source_normaliseret.docx'; _doc(source); original=source.read_bytes()
    findings=analyze_direct_right_indent(source); assert len(findings)==1 and findings[0].right_indent_twips==5016
    result=normalize_direct_right_indent(source,output,[2])
    assert result.changed==1 and result.output_text_equal and source.read_bytes()==original
    assert analyze_direct_right_indent(output)==()

def test_normalization_does_not_change_unselected_indent(tmp_path):
    source=tmp_path/'source.docx'; output=tmp_path/'out.docx'; _doc(source)
    normalize_direct_right_indent(source,output,[])
    assert len(analyze_direct_right_indent(output))==1
