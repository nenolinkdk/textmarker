from pathlib import Path
import fitz
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QTextCursor
from PySide6.QtWidgets import QDialog,QHBoxLayout,QVBoxLayout,QLabel,QPushButton,QPlainTextEdit,QSpinBox,QSlider,QSplitter
from textmarker.pdf_docx_checker.extract import extract_docx

class PdfDocxCompareWindow(QDialog):
    def __init__(self,pdf_path,docx_path,findings,parent=None):
        super().__init__(parent); self.setWindowTitle('Sammenlign dokumenter'); self.resize(1200,760); self.pdf=fitz.open(str(pdf_path)); self.docx=extract_docx(docx_path); self.findings=findings; self.pdf_page=0; self.docx_index=0
        root=QVBoxLayout(self); self.info=QLabel('Synkronisering følger tekstalignment; PDF-side og DOCX-afsnit er ikke nødvendigvis én-til-én.'); root.addWidget(self.info); split=QSplitter(Qt.Orientation.Horizontal); self.pdf_view=QLabel(); self.pdf_view.setAlignment(Qt.AlignmentFlag.AlignCenter); self.docx_view=QPlainTextEdit(); self.docx_view.setReadOnly(True); split.addWidget(self.pdf_view); split.addWidget(self.docx_view); root.addWidget(split)
        controls=QHBoxLayout(); self.prev=QPushButton('Forrige'); self.next=QPushButton('Næste'); self.zoom=QSlider(Qt.Orientation.Horizontal); self.zoom.setRange(50,200); self.zoom.setValue(100); self.close_btn=QPushButton('Luk'); [controls.addWidget(w) for w in (self.prev,self.next,QLabel('Zoom'),self.zoom,self.close_btn)]; root.addLayout(controls); self.prev.clicked.connect(lambda:self.show_page(self.pdf_page-1)); self.next.clicked.connect(lambda:self.show_page(self.pdf_page+1)); self.zoom.valueChanged.connect(lambda _:self.show_page(self.pdf_page)); self.close_btn.clicked.connect(self.close); self.show_page(0)
    def show_page(self,index):
        self.pdf_page=max(0,min(index,self.pdf.page_count-1)); page=self.pdf[self.pdf_page]; pix=page.get_pixmap(matrix=fitz.Matrix(self.zoom.value()/100,self.zoom.value()/100),alpha=False); self.pdf_view.setPixmap(QPixmap.fromImage(__import__('PySide6.QtGui',fromlist=['QImage']).QImage(pix.samples,pix.width,pix.height,pix.stride,__import__('PySide6.QtGui',fromlist=['QImage']).QImage.Format.Format_RGB888).copy())); self.docx_view.setPlainText('\n\n'.join(f'{s.location}. {s.text}' for s in self.docx.segments)); self.info.setText(f'PDF-side {self.pdf_page+1}/{self.pdf.page_count} · DOCX-visning (tekststruktur) · Zoom {self.zoom.value()}%')
