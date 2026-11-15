from pathlib import Path
from PySide6.QtWidgets import QApplication
from textmarker.multilingual.rule_packs import RulePackStore
from textmarker.ui.rule_pack_window import RulePackWindow
from textmarker.ui.launcher import AppShell

EXAMPLE=Path(__file__).parents[1]/'data'/'examples'/'canonical_rule_pack.csv'

def test_example_rule_pack_is_direct_and_idempotent(tmp_path):
    store=RulePackStore(tmp_path/'packs'); first=store.import_example(EXAMPLE); second=store.import_example(EXAMPLE)
    assert first['added'] and not second['added']; assert second['rules']==5; assert len(store.load('demo-pack').rules)==5

def test_rule_pack_window_exposes_example_format_table_and_project_actions(tmp_path):
    app=QApplication.instance() or QApplication([]); window=RulePackWindow(tmp_path/'packs'); assert window.example_button.text()=='Indlæs eksempelregler'; window.load_examples(); assert window.table.rowCount()==5; assert 'demonstrationsdata' in window.status.text(); window.close()

def test_settings_workspace_keeps_natural_width_and_navigation():
    app=QApplication.instance() or QApplication([]); shell=AppShell(); shell.resize(1477,915); shell.show(); shell.select_page(10); shell.settings_intro.open.click(); app.processEvents(); assert shell.settings_stack.widget(1).minimumWidth()>=680; assert shell.settings_stack.currentIndex()==1; shell.close()
