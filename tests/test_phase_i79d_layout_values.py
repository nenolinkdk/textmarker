from PySide6.QtWidgets import QApplication
from textmarker.ui.comparison_window import ComparisonWindow

def test_comparison_values_are_field_based_and_detail_panel_is_read_only():
    app=QApplication.instance() or QApplication([]); dialog=ComparisonWindow(); dialog.load_examples(); dialog.table.setCurrentCell(0,0); dialog.show_detail()
    assert "{'" not in dialog.table.item(0,2).text(); assert ':' in dialog.table.item(0,2).text(); assert dialog.detail.isReadOnly(); dialog.close()

def test_settings_workspace_is_wide_and_flexible():
    from textmarker.ui.launcher import AppShell
    shell=AppShell(); shell.nav.setCurrentRow(10); shell.settings_intro.open.click(); assert shell.settings_stack.widget(1).minimumWidth() >= 760; assert shell.ui_language.minimumWidth() >= 360; shell.close()
