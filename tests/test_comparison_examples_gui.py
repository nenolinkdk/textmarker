from pathlib import Path
from PySide6.QtWidgets import QApplication
from textmarker.ui.comparison_window import ComparisonWindow

def test_all_example_pairs_load_and_compare_without_file_dialog(monkeypatch):
    app=QApplication.instance() or QApplication([])
    dialog=ComparisonWindow()
    monkeypatch.setattr('textmarker.ui.comparison_window.QFileDialog.getOpenFileName', lambda *args: (_ for _ in ()).throw(AssertionError('filvælger må ikke bruges')))
    for kind in ('terminology','rules','wordlist'):
        dialog.kind.setCurrentIndex({'terminology':0,'rules':1,'wordlist':2}[kind]); dialog.load_examples()
        assert dialog.summary is not None
        assert dialog.table.rowCount() > 0
        assert Path(dialog.file_a).parent.name == 'comparison_examples'
        assert Path(dialog.file_b).parent.name == 'comparison_examples'
    dialog.close()
