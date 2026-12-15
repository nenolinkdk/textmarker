from pathlib import Path
import sys

from PySide6.QtCore import QEvent, QTimer, QUrl, Qt, QPoint
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QCheckBox, QDialog, QFileDialog, QFormLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QScrollArea, QToolTip, QTextBrowser, QVBoxLayout, QWidget
from urllib.parse import unquote

from textmarker.translation_lookup import build_word_index, entries_for_lookup, load_xlsx_dictionary, make_lookup_html
from textmarker.translation_comments import create_translation_comment_copy


class TranslationLookupWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Oversættelsesordliste')
        self.resize(900, 650)
        self.dictionary = {}
        self.word_index = {}
        self.current_hover = None
        self.hover_popup = None
        self.hover_popup_href = None
        self.hover_timer = QTimer(self)
        self.hover_timer.setSingleShot(True)
        self.hover_timer.setInterval(350)
        self.hover_timer.timeout.connect(self.show_hover_translation)
        self.close_hover_timer = QTimer(self)
        self.close_hover_timer.setSingleShot(True)
        self.close_hover_timer.setInterval(500)
        self.close_hover_timer.timeout.connect(self.close_hover_popup)
        self.dictionary_path = QLineEdit()
        self.document_path = QLineEdit()
        self.status = QLabel('Indlæs en Excel-ordliste og et Word- eller PDF-dokument.')
        self.viewer = QTextBrowser()
        self.viewer.setOpenLinks(False)
        self.viewer.setMouseTracking(True)
        self.viewer.viewport().setMouseTracking(True)
        self.viewer.viewport().installEventFilter(self)
        self.viewer.anchorClicked.connect(self.show_translation)
        self.load_list = QPushButton('Indlæs Excel-ordliste')
        self.load_document = QPushButton('Indlæs Word/PDF')
        self.word_comments = QPushButton('Opret Word-kopi med oversættelseskommentarer')
        self.word_comments.setEnabled(False)
        self.has_header = QCheckBox('Første udfyldte række er overskrifter')
        self.has_header.setChecked(True)
        self.include_related = QCheckBox('Medtag relaterede udtryk fra ordlisten')
        self.include_related.setChecked(True)
        self.include_related.toggled.connect(lambda: self.load_document_text(self.document_path.text()) if self.document_path.text() else None)
        self.load_list.clicked.connect(self.choose_dictionary)
        self.load_document.clicked.connect(self.choose_document)
        self.word_comments.clicked.connect(self.create_word_copy)
        form = QFormLayout()
        form.addRow('Ordliste', self._row(self.dictionary_path, self.load_list))
        form.addRow('', self.has_header)
        form.addRow('', self.include_related)
        form.addRow('Dokument', self._row(self.document_path, self.load_document))
        form.addRow('', self.word_comments)
        form.addRow(self.status)
        form.addRow(self.viewer)
        root = __import__('PySide6.QtWidgets', fromlist=['QWidget']).QWidget()
        root.setLayout(form)
        self.setCentralWidget(root)

    def _row(self, edit, button):
        row = __import__('PySide6.QtWidgets', fromlist=['QHBoxLayout']).QHBoxLayout()
        row.addWidget(edit)
        row.addWidget(button)
        return row

    def choose_dictionary(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Vælg Excel-ordliste', '', 'Excel (*.xlsx)')
        if not path:
            return
        try:
            self.dictionary = load_xlsx_dictionary(path, has_header=self.has_header.isChecked())
            self.word_index = build_word_index(self.dictionary)
            self.dictionary_path.setText(path)
            self.status.setText(f'Ordliste indlæst: {len(self.dictionary)} unikke opslag.')
            if self.document_path.text():
                self.load_document_text(self.document_path.text())
        except Exception as exc:
            QMessageBox.warning(self, 'Ordliste kunne ikke indlæses', str(exc))

    def choose_document(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Vælg Word- eller PDF-dokument', '', 'Dokumenter (*.docx *.pdf *.txt)')
        if path:
            self.document_path.setText(path)
            self.load_document_text(path)

    def load_document_text(self, path):
        try:
            suffix = Path(path).suffix.casefold()
            if suffix == '.docx':
                from docx import Document
                text = '\n\n'.join(p.text for p in Document(path).paragraphs)
            elif suffix == '.pdf':
                import fitz
                with fitz.open(path) as pdf:
                    text = '\n\n'.join(page.get_text() for page in pdf)
            else:
                text = Path(path).read_text(encoding='utf-8')
            self.viewer.setHtml(make_lookup_html(text, self.dictionary, self.include_related.isChecked(), self.word_index))
            self.word_comments.setEnabled(suffix == '.docx' and bool(self.dictionary))
            self.status.setText(f'Dokument indlæst: {len(text)} tegn. Klik på et markeret ord eller udtryk.')
        except Exception as exc:
            QMessageBox.warning(self, 'Dokument kunne ikke indlæses', str(exc))

    def create_word_copy(self):
        source = Path(self.document_path.text())
        if source.suffix.casefold() != '.docx' or not self.dictionary:
            return
        target, _ = QFileDialog.getSaveFileName(self, 'Gem Word-kopi med kommentarer', str(source.with_name(source.stem + '_oversaettelser.docx')), 'Word-dokument (*.docx)')
        if not target:
            return
        try:
            count = create_translation_comment_copy(source, target, self.dictionary)
            self.status.setText(f'Word-kopi oprettet: {count} oversættelseskommentarer.')
        except Exception as exc:
            QMessageBox.warning(self, 'Word-kopi kunne ikke oprettes', str(exc))

    def show_translation(self, url: QUrl):
        raw = url.toString()[len('lookup:'):]
        kind, encoded = raw.split(':', 1)
        source = unquote(encoded)
        self.show_entries(source, kind)

    def show_entries(self, source, kind):
        entries = entries_for_lookup(source, self.dictionary, self.include_related.isChecked(), self.word_index)
        if kind == 'related':
            entries = tuple(entry for entry in entries if entry.related)
        if not entries:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle('Oversættelser')
        dialog.resize(520, 360)
        layout = QVBoxLayout(dialog)
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        content = QWidget(); content_layout = QVBoxLayout(content)
        direct = [entry for entry in entries if not entry.related]
        related = [entry for entry in entries if entry.related]
        for title, group in (('Direkte fund', direct), ('Relaterede udtryk fra ordlisten', related)):
            if not group: continue
            content_layout.addWidget(QLabel(f'<b>{title}</b>'))
            for entry in group:
                content_layout.addWidget(QLabel(f'<b>{entry.source}</b><br>{" / ".join(entry.translations)}'))
        content_layout.addStretch()
        scroll.setWidget(content); layout.addWidget(scroll); dialog.exec()

    def eventFilter(self, watched, event):
        if watched is self.viewer.viewport() and event.type() == QEvent.Type.MouseMove:
            href = self.viewer.anchorAt(event.position().toPoint())
            if href and href.startswith('lookup:'):
                self.close_hover_timer.stop()
                if href != self.current_hover:
                    self.current_hover = href
                    self.hover_timer.start()
            else:
                self.current_hover = None
                self.hover_timer.stop()
                self.schedule_hover_close()
        elif watched is self.viewer.viewport() and event.type() == QEvent.Type.Leave:
            self.current_hover = None
            self.hover_timer.stop()
            self.schedule_hover_close()
        elif self.hover_popup is not None and watched is self.hover_popup:
            if event.type() in (QEvent.Type.Enter, QEvent.Type.MouseMove):
                self.close_hover_timer.stop()
            elif event.type() == QEvent.Type.Leave:
                self.schedule_hover_close()
        return super().eventFilter(watched, event)

    def schedule_hover_close(self):
        if self.hover_popup is not None:
            self.close_hover_timer.start()

    def close_hover_popup(self):
        if self.hover_popup is not None:
            self.hover_popup.close()
            self.hover_popup.deleteLater()
            self.hover_popup = None
            self.hover_popup_href = None

    def show_hover_translation(self):
        if not self.current_hover:
            return
        raw = self.current_hover[len('lookup:'):]
        kind, encoded = raw.split(':', 1)
        source = unquote(encoded)
        entries = entries_for_lookup(source, self.dictionary, self.include_related.isChecked(), self.word_index)
        if kind == 'related':
            entries = tuple(entry for entry in entries if entry.related)
        if not entries:
            return
        self.close_hover_timer.stop()
        if self.hover_popup is not None and self.hover_popup_href == self.current_hover:
            return
        self.close_hover_popup()
        popup = QDialog(self, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        popup.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        popup.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        popup.setMouseTracking(True)
        popup.installEventFilter(self)
        popup.setWindowTitle('Oversættelser')
        popup.resize(520, 360)
        layout = QVBoxLayout(popup)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setMouseTracking(True)
        content = QWidget(); content.setMouseTracking(True); content_layout = QVBoxLayout(content)
        direct = [entry for entry in entries if not entry.related]
        related = [entry for entry in entries if entry.related]
        for title, group in (('Direkte fund', direct), ('Relaterede udtryk fra ordlisten', related)):
            if not group: continue
            content_layout.addWidget(QLabel(f'<b>{title}</b>'))
            for entry in group:
                content_layout.addWidget(QLabel(f'<b>{entry.source}</b><br>{" / ".join(entry.translations)}'))
        content_layout.addStretch(); scroll.setWidget(content); layout.addWidget(scroll)
        self.hover_popup = popup
        self.hover_popup_href = self.current_hover
        popup.move(QCursor.pos() + QPoint(12, 12))
        popup.show()
