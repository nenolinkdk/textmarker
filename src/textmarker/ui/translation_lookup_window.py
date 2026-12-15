from pathlib import Path
import sys

from PySide6.QtCore import QEvent, QTimer, QUrl
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QCheckBox, QFileDialog, QFormLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QToolTip, QTextBrowser

from textmarker.translation_lookup import load_xlsx_dictionary, make_lookup_html
from textmarker.translation_comments import create_translation_comment_copy


class TranslationLookupWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Oversættelsesordliste')
        self.resize(900, 650)
        self.dictionary = {}
        self.current_hover = None
        self.hover_timer = QTimer(self)
        self.hover_timer.setSingleShot(True)
        self.hover_timer.setInterval(350)
        self.hover_timer.timeout.connect(self.show_hover_translation)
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
        self.load_list.clicked.connect(self.choose_dictionary)
        self.load_document.clicked.connect(self.choose_document)
        self.word_comments.clicked.connect(self.create_word_copy)
        form = QFormLayout()
        form.addRow('Ordliste', self._row(self.dictionary_path, self.load_list))
        form.addRow('', self.has_header)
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
            self.viewer.setHtml(make_lookup_html(text, self.dictionary))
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
        source = url.toString()[len('lookup:'):]
        key = source.casefold()
        translations = self.dictionary.get(key, ())
        if translations:
            QMessageBox.information(self, 'Oversættelse', f'{source}\n\n' + ' / '.join(translations))

    def eventFilter(self, watched, event):
        if watched is self.viewer.viewport() and event.type() == QEvent.Type.MouseMove:
            href = self.viewer.anchorAt(event.position().toPoint())
            if href and href.startswith('lookup:'):
                if href != self.current_hover:
                    self.current_hover = href
                    self.hover_timer.start()
            else:
                self.current_hover = None
                self.hover_timer.stop()
                QToolTip.hideText()
        elif watched is self.viewer.viewport() and event.type() == QEvent.Type.Leave:
            self.current_hover = None
            self.hover_timer.stop()
            QToolTip.hideText()
        return super().eventFilter(watched, event)

    def show_hover_translation(self):
        if not self.current_hover:
            return
        source = self.current_hover[len('lookup:'):]
        translations = self.dictionary.get(source.casefold(), ())
        if translations:
            QToolTip.showText(QCursor.pos(), f'{source}\n' + ' / '.join(translations), self.viewer)
