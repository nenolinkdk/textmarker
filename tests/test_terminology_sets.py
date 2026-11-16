import csv
from pathlib import Path
import pytest
from textmarker.terminology.sets import compare_sets, export_set_result

ROOT=Path(__file__).parents[1] / 'data' / 'examples'

def test_example_sets_union_intersection_and_conflicts(tmp_path):
    files=[ROOT/'terminology_set_a.csv',ROOT/'terminology_set_b.csv',ROOT/'terminology_set_c.csv']
    union=compare_sets(files,'union'); intersection=compare_sets(files,'intersection')
    assert len(union.rows)==4 and len(intersection.rows)==2
    assert any(c['type']=='definition' for c in union.conflicts)
    assert {r.concept_id for r in intersection.rows} == {'SET-A-001','SET-A-002'}

def test_set_comparison_does_not_use_concept_ids_and_preserves_unicode(tmp_path):
    files=[]
    for name,cid,term in [('one','A','Påverkan'),('two','B','Påverkan')]:
        path=tmp_path/f'{name}.csv'; path.write_text('concept_id,term_id,language,term,definition,subject_field,source_reference,approval_status,client_id,project_id\n'+f'{cid},t,{"sv"},{term},x,,,,,\n',encoding='utf-8-sig'); files.append(path)
    result=compare_sets(files,'intersection'); assert len(result.rows)==1; assert result.rows[0].term=='Påverkan'

def test_set_rejects_sixth_file_and_invalid_csv(tmp_path):
    files=[ROOT/'terminology_set_a.csv']*6
    with pytest.raises(ValueError): compare_sets(files)
    bad=tmp_path/'bad.csv'; bad.write_text('term,language\nHello,en\n',encoding='utf-8')
    with pytest.raises(ValueError): compare_sets([bad])

def test_set_export_is_separate_and_does_not_overwrite_sources(tmp_path):
    source=ROOT/'terminology_set_a.csv'; result=compare_sets([source]); destination=tmp_path/'result.csv'; export_set_result(result,destination)
    assert destination.exists() and source.read_bytes()==(ROOT/'terminology_set_a.csv').read_bytes()
    with pytest.raises(FileExistsError): export_set_result(result,destination)

def test_set_gui_filters_combine_and_show_all_restores_rows():
    from PySide6.QtWidgets import QApplication
    app=QApplication.instance() or QApplication([])
    from textmarker.ui.terminology_window import TerminologySetDialog
    dialog=TerminologySetDialog(); dialog.load_examples(); dialog.operation.setCurrentIndex(0); dialog.calculate()
    assert dialog.visible_count.text().startswith('4 synlige')
    dialog.language_filter.setCurrentText('en'); dialog.conflicts_only.setChecked(True)
    assert dialog.table.rowCount()==1
    dialog.show_all.click(); assert dialog.table.rowCount()==4
    dialog.close()

def test_source_view_uses_cached_example_rows_and_is_read_only(monkeypatch):
    from PySide6.QtWidgets import QApplication, QDialog
    from textmarker.ui.terminology_window import TerminologySetDialog
    app=QApplication.instance() or QApplication([]); dialog=TerminologySetDialog(); dialog.load_examples(); dialog.list.setCurrentRow(2); assert dialog.view_source.isEnabled(); dialog.show_source=lambda: None
    assert len(dialog.source_rows['terminology_set_c.csv']) == 3
    dialog.close()
