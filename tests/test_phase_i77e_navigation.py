from PySide6.QtWidgets import QApplication

from textmarker.ui.launcher import AppShell


def test_settings_open_module_activates_project_settings_workspace(monkeypatch):
    app = QApplication.instance() or QApplication([])
    shell = AppShell()
    shell.settings_intro.open.click()
    assert shell.nav.currentRow() == 10
    assert 'Projektindstillinger' in shell.context.text()
    assert shell.settings_form.rowCount() >= 6
    shell.close()


def test_project_workflow_open_module_activates_embedded_workspace():
    app = QApplication.instance() or QApplication([])
    shell = AppShell()
    shell.workflow_intro.open.click()
    assert shell.nav.currentRow() == 1
    assert shell.workflow_scroll.widget() is shell.workflow
    assert shell.workflow.findChild(type(shell.workflow.name)) is shell.workflow.name
    shell.close()

