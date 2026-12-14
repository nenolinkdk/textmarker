from pathlib import Path
from zipfile import ZipFile
from textmarker.input.terms import parse_terms
from textmarker.docx.highlighter import mark_docx
from docx import Document

ROOT=Path(__file__).parents[1]
def test_sensitive_danish_list_has_words_and_phrases():
    terms=parse_terms(ROOT/'data/examples/sensitive_words_da.csv')
    assert any(t.expression=='hold kæft' for t in terms)
    assert all(t.highlight_color=='yellow' for t in terms)

def test_sensitive_marking_reuses_unicode_whole_word_and_preserves_source(tmp_path):
    source=tmp_path/'source.docx'; output=tmp_path/'marked.docx'; d=Document(); d.add_paragraph('IDIOT og en hold kæft type; idioter må ikke matche.'); d.save(source)
    original=source.read_bytes(); terms=parse_terms(ROOT/'data/examples/sensitive_words_da.csv'); spans=mark_docx(source,output,terms,case_sensitive=False,whole_words=True)
    assert len(spans)==2 and source.read_bytes()==original
    with ZipFile(output) as z: xml=z.read('word/document.xml'); assert b'w:highlight' in xml and b'w:val="yellow"' in xml

def test_text_marker_exposes_sensitive_action_and_bundled_list():
    from PySide6.QtWidgets import QApplication
    from textmarker.ui.ui_texts import set_current_locale
    from textmarker.ui.main_window import MainWindow
    set_current_locale('da'); app=QApplication.instance() or QApplication([]); window=MainWindow()
    assert window.sensitive.text()=='Markér følsomme ord og udtryk'
    window.mark_sensitive()
    assert window.terms.text().endswith('data\\examples\\sensitive_words_da.csv')
    window.close(); app.processEvents()
