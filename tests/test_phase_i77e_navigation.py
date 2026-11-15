from PySide6.QtWidgets import QApplication

from textmarker.ui.launcher import AppShell


def test_settings_open_module_activates_project_settings_workspace(monkeypatch):
    app = QApplication.instance() or QApplication([])
    shell = AppShell()
    shell.show()
    app.processEvents()
    shell.select_page(10)
    assert shell.settings_stack.currentIndex() == 0
    assert shell.settings_intro.isVisible()
    assert not shell.settings_stack.widget(1).isVisible()
    shell.settings_intro.open.click()
    assert shell.settings_stack.currentIndex() == 1
    assert not shell.settings_intro.isVisible()
    assert shell.settings_stack.widget(1).isVisible()
    assert 'Projektindstillinger' in shell.context.text()
    assert shell.settings_form.rowCount() >= 6
    shell.settings_stack.widget(1).findChildren(type(shell.settings_intro.open))[0].click()
    assert shell.settings_stack.currentIndex() == 0
    shell.close()


def test_project_workflow_open_module_activates_embedded_workspace():
    app = QApplication.instance() or QApplication([])
    shell = AppShell()
    shell.show()
    app.processEvents()
    shell.select_page(1)
    assert shell.workflow_stack.currentIndex() == 0
    shell.workflow_intro.open.click()
    assert shell.workflow_stack.currentIndex() == 1
    assert not shell.workflow_intro.isVisible()
    assert shell.workflow_stack.widget(1).isVisible()
    assert shell.workflow_scroll.widget() is shell.workflow
    assert shell.workflow.findChild(type(shell.workflow.name)) is shell.workflow.name
    shell.close()

