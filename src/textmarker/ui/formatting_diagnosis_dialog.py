from pathlib import Path
from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QTableWidget,QTableWidgetItem,QPushButton,QFileDialog,QMessageBox,QLabel
from PySide6.QtCore import Qt
from textmarker.docx.paragraph_diagnosis import diagnose_paragraphs,write_html_report
from textmarker.docx.format_normalization import normalize_direct_right_indent

class FormattingDiagnosisDialog(QDialog):
    def __init__(self,docx_path,alignments=(),parent=None):
        super().__init__(parent); self.docx_path=Path(docx_path); self.setWindowTitle('Formateringsdiagnose'); self.resize(1050,600)
        self.findings=diagnose_paragraphs(self.docx_path,alignments); self.table=QTableWidget(len(self.findings),9); self.table.setHorizontalHeaderLabels(['Ret','DOCX-afsnit','PDF-side','Tekstuddrag','Typografi','Venstre cm','Højre cm','Effektiv bredde cm','Foreslået rettelse'])
        for row,f in enumerate(self.findings):
            check=QTableWidgetItem(); check.setFlags(Qt.ItemIsUserCheckable|Qt.ItemIsEnabled); check.setCheckState(Qt.Unchecked); self.table.setItem(row,0,check)
            vals=[f.paragraph_index,', '.join(map(str,f.pdf_pages)) or '—',f.text[:180],f.style,f'{f.left_indent_twips/56.7:.2f}',f'{f.right_indent_twips/56.7:.2f}',f'{(f.effective_width_twips or 0)/56.7:.2f}']
            vals.append('Fjern direkte højreindrykning')
            for col,val in enumerate(vals,1): self.table.setItem(row,col,QTableWidgetItem(str(val)))
        self.count=QLabel('0 valgte'); self.select=QPushButton('Vælg alle'); self.clear=QPushButton('Fravælg alle'); self.report=QPushButton('Vis HTML-kontrolrapport'); self.normalize=QPushButton('Normalisér valgte afsnit'); self.open=QPushButton('Åbn normaliseret DOCX'); self.open.setEnabled(False)
        row=QHBoxLayout(); [row.addWidget(w) for w in (self.select,self.clear,self.report,self.normalize,self.open)]; row.addWidget(self.count); lay=QVBoxLayout(self); lay.addWidget(self.table); lay.addLayout(row); self.table.itemChanged.connect(self._count); self.select.clicked.connect(lambda:self._set(True)); self.clear.clicked.connect(lambda:self._set(False)); self.report.clicked.connect(self._report); self.normalize.clicked.connect(self._normalize); self.open.clicked.connect(self._open)
    def _set(self,state):
        self.table.blockSignals(True)
        for r in range(self.table.rowCount()): self.table.item(r,0).setCheckState(Qt.Checked if state else Qt.Unchecked)
        self.table.blockSignals(False); self._count()
    def _count(self): self.count.setText(f'{sum(self.table.item(r,0).checkState()==Qt.Checked for r in range(self.table.rowCount()))} valgte')
    def _selected(self): return [self.findings[r].paragraph_index for r in range(self.table.rowCount()) if self.table.item(r,0).checkState()==Qt.Checked]
    def _report(self):
        target,_=QFileDialog.getSaveFileName(self,'Gem HTML-rapport',str(self.docx_path.with_suffix('.formattering.html')),'HTML (*.html)')
        if target: write_html_report(self.findings,target)
    def _normalize(self):
        selected=self._selected()
        if not selected: QMessageBox.information(self,'Normalisering','Vælg mindst ét afsnit.'); return
        target,_=QFileDialog.getSaveFileName(self,'Gem normaliseret DOCX',str(self.docx_path.with_name(self.docx_path.stem+'_normaliseret.docx')),'DOCX (*.docx)')
        if target:
            result=normalize_direct_right_indent(self.docx_path,target,selected); self.output=Path(target); self.open.setEnabled(True)
            log=self.output.with_suffix('.normalisering.log')
            log.write_text('\n'.join(f'afsnit={f.paragraph_index}; direkte_højreindrykning={f.right_indent_twips} twips; ny værdi=nedarvet; årsag=godkendt af bruger' for f in self.findings if f.paragraph_index in selected)+'\n',encoding='utf-8')
            QMessageBox.information(self,'Normalisering',f'{result.changed} afsnit normaliseret. Tekst bevaret: {result.output_text_equal}.\nÆndringslog: {log.name}')
    def _open(self):
        if getattr(self,'output',None): from PySide6.QtGui import QDesktopServices; from PySide6.QtCore import QUrl; QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.output.resolve())))
