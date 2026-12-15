from pathlib import Path
import sys

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QFileDialog, QFormLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QTextBrowser

from textmarker.translation_lookup import load_xlsx_dictionary, make_lookup_html


class TranslationLookupWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Oversættelsesordliste')
        self.resize(900, 650)
        self.dictionary = {}
        self.dictionary_path = QLineEdit()
        self.document_path = QLineEdit()
        self.status = QLabel('Indlæs en Excel-ordliste og et Word- eller PDF-dokument.')
        self.viewer = QTextBrowser()
        self.viewer.setOpenLinks(False)
        self.viewer.anchorClicked.connect(self.show_translation)
        self.load_list = QPushButton('Indlæs Excel-ordliste')
        self.load_document = QPushButton('Indlæs Word/PDF')
        self.load_list.clicked.connect(self.choose_dictionary)
        self.load_document.clicked.connect(self.choose_document)
        form = QFormLayout()
        form.addRow('Ordliste', self._row(self.dictionary_path, self.load_list))
        form.addRow('Dokument', self._row(self.document_path, self.load_document))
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
            self.dictionary = load_xlsx_dictionary(path)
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
            self.status.setText(f'Dokument indlæst: {len(text)} tegn. Klik på et markeret ord eller udtryk.')
        except Exception as exc:
            QMessageBox.warning(self, 'Dokument kunne ikke indlæses', str(exc))

    def show_translation(self, url: QUrl):
        source = url.toString()[len('lookup:'):].casefold()
        translations = self.dictionary.get(source, ())
        if translations:
            QMessageBox.information(self, 'Oversættelse', f'{source}\n\n' + ' / '.join(translations))
