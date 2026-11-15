from pathlib import Path
from PySide6.QtWidgets import QApplication
from textmarker.ui.terminology_window import TerminologyWindow, ConceptTermDialog
from textmarker.terminology.repository import TerminologyRepository

def test_manual_create_and_add_term_persist_and_share_concept(tmp_path, monkeypatch):
    app=QApplication.instance() or QApplication([]); window=TerminologyWindow(tmp_path/'terms.sqlite')
    class CreateDialog:
        def __init__(self,*a): self.term=type('X',(),{'text':lambda s:'Hello'})(); self.language=type('X',(),{'text':lambda s:'en'})(); self.definition=type('X',(),{'text':lambda s:'Greeting'})(); self.subject=type('X',(),{'text':lambda s:'General'})(); self.status=type('X',(),{'currentData':lambda s:'preferred'})()
        def exec(self): return 1
    monkeypatch.setattr('textmarker.ui.terminology_window.ConceptTermDialog',CreateDialog); window.create(); assert window.repo.search(expression='Hello')[0].language=='en'; cid=window.repo.search(expression='Hello')[0].concept_id; window._select_concept(cid)
    class AddDialog(CreateDialog):
        def __init__(self,*a): super().__init__(); self.term=type('X',(),{'text':lambda s:'Hej'})(); self.language=type('X',(),{'text':lambda s:'da'})()
    monkeypatch.setattr('textmarker.ui.terminology_window.ConceptTermDialog',AddDialog); window.add(); assert {t.term for t in window.repo.terms_for_concept(cid)}=={'Hello','Hej'}; window.close()
    reopened=TerminologyWindow(tmp_path/'terms.sqlite'); reopened._select_concept(cid); assert reopened.terms.count()==2; assert 'Hello' in reopened.concepts.item(0).text() or 'Hej' in reopened.concepts.item(0).text(); reopened.close()

def test_term_selection_populates_actual_fields_and_example_labels(tmp_path):
    app=QApplication.instance() or QApplication([]); window=TerminologyWindow(tmp_path/'terms.sqlite'); window.load_examples(); assert window.concepts.item(0).text()!='CON001'; window.select(0); assert window.terms.count()==1; assert window.term.text() != '' and window.term_language.text() != ''; window.close()

def test_add_term_dialog_shows_selected_concept_and_uses_captured_id(tmp_path, monkeypatch):
    app=QApplication.instance() or QApplication([]); window=TerminologyWindow(tmp_path/'terms.sqlite')
    class CreateDialog:
        def __init__(self,*a): self.term=type('X',(),{'text':lambda s:'Hello'})(); self.language=type('X',(),{'text':lambda s:'en'})(); self.definition=type('X',(),{'text':lambda s:''})(); self.subject=type('X',(),{'text':lambda s:''})(); self.status=type('X',(),{'currentData':lambda s:'preferred'})()
        def exec(self): return 1
    monkeypatch.setattr('textmarker.ui.terminology_window.ConceptTermDialog',CreateDialog); window.create(); cid=window.current; seen={}
    class AddDialog(CreateDialog):
        def __init__(self,parent,existing_concept,concept_label):
            seen['id']=existing_concept; seen['label']=concept_label; super().__init__(); self.term=type('X',(),{'text':lambda s:'Hej'})(); self.language=type('X',(),{'text':lambda s:'da'})()
    monkeypatch.setattr('textmarker.ui.terminology_window.ConceptTermDialog',AddDialog); window.add()
    assert seen == {'id':cid,'label':'Hello'}; assert {t.term for t in window.repo.terms_for_concept(cid)} == {'Hello','Hej'}; assert window.terms.currentItem().text().startswith('Hej'); window.close()

def test_new_and_existing_dialogs_have_distinct_term_labels(tmp_path):
    app=QApplication.instance() or QApplication([]); new=ConceptTermDialog(); existing=ConceptTermDialog(existing_concept='c1',concept_label='Hello')
    assert new.windowTitle() == 'Opret nyt begreb'; assert existing.windowTitle() == 'Tilføj term til valgt begreb'
    assert any(label.text() == 'Hello' for label in existing.findChildren(__import__('PySide6.QtWidgets',fromlist=['QLabel']).QLabel)); new.close(); existing.close()
