from PySide6.QtWidgets import QApplication
from textmarker.ui.launcher import AppShell
from textmarker.ui.comparison_window import ComparisonWindow

def test_comparison_actions_are_available_from_relevant_module_pages(monkeypatch):
    app=QApplication.instance() or QApplication([]); shell=AppShell()
    for row in (6,10):
        shell.nav.setCurrentRow(row); page=shell.pages.currentWidget(); assert not page.compare.isHidden(); assert shell.nav.currentRow()==row
    shell.nav.setCurrentRow(8); assert shell.nav.currentRow()==8; shell.close()

def test_example_pair_click_populates_results_and_summary_without_file_picker(monkeypatch):
    app=QApplication.instance() or QApplication([]); dialog=ComparisonWindow()
    monkeypatch.setattr('textmarker.ui.comparison_window.QFileDialog.getOpenFileName', lambda *a: (_ for _ in ()).throw(AssertionError('file picker used')))
    dialog.examples.click(); assert dialog.table.rowCount()>0; assert dialog.csv.isEnabled() and dialog.html.isEnabled(); assert 'gennemført' in dialog.summary_label.text(); dialog.close()
