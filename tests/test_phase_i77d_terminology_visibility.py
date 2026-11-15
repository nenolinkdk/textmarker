from pathlib import Path

from PySide6.QtWidgets import QApplication

from textmarker.terminology.csv_io import canonical_mapping, import_csv, preview_csv
from textmarker.ui.terminology_window import TerminologyWindow


def test_terminology_empty_state_and_imported_rows_are_visible(tmp_path):
    app = QApplication.instance() or QApplication([])
    window = TerminologyWindow(tmp_path / 'terms.sqlite')
    assert 'Ingen termer endnu' in window.empty_state.text()
    example = Path(__file__).parents[1] / 'data' / 'examples' / 'terminology_import.csv'
    result = import_csv(window.repo, example, canonical_mapping(preview_csv(example).headers))
    window.refresh()
    assert result['terms'] == 5
    assert window.concepts.count() == 5
    assert window.empty_state.text() == ''
    assert '5 begreber' in window.count_status.text()
    window.concepts.setCurrentRow(0)
    assert window.terms.count() == 1
    window.close()


def test_show_all_clears_filters_and_restores_rows(tmp_path):
    app = QApplication.instance() or QApplication([])
    window = TerminologyWindow(tmp_path / 'terms.sqlite')
    example = Path(__file__).parents[1] / 'data' / 'examples' / 'terminology_import.csv'
    import_csv(window.repo, example, canonical_mapping(preview_csv(example).headers))
    window.language.setText('fr')
    assert window.concepts.count() == 0
    assert 'Vis alle' in window.show_all.text()
    window.clear_filters()
    assert window.concepts.count() == 5
    window.close()
