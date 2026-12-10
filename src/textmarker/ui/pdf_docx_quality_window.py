from pathlib import Path
import sys
from PySide6.QtCore import QObject, QThread, Signal, Slot, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog, QProgressBar, QTableWidget, QTableWidgetItem, QPlainTextEdit, QMessageBox, QCheckBox, QComboBox
from textmarker.pdf_docx_checker.extract import extract_pdf, extract_docx
from textmarker.pdf_docx_checker.analyzer import analyze_documents
from textmarker.pdf_docx_checker.reports import export_csv, export_html
from textmarker.pdf_docx_checker.marking import create_marked_docx_with_status, MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED
from textmarker.ui.pdf_docx_compare_window import PdfDocxCompareWindow
from textmarker.ui.pdf_silent_error_window import PdfSilentErrorWindow

class _Worker(QObject):
    done=Signal(object,object,object); failed=Signal(str); cancelled=Signal(); progress=Signal(str,int)
    def __init__(self,pdf,docx): super().__init__(); self.pdf=pdf; self.docx=docx; self.cancel_requested=False
    @Slot()
    def run(self):
        try:
            self.progress.emit('Indlæser PDF…', 15); p=extract_pdf(self.pdf)
            if self.cancel_requested: self.cancelled.emit(); return
            self.progress.emit('Indlæser Word-dokument…', 40); d=extract_docx(self.docx)
            if self.cancel_requested: self.cancelled.emit(); return
            self.progress.emit('Sammenligner dokumenter…', 70); result=analyze_documents(p,d)
            if self.cancel_requested: self.cancelled.emit(); return
            self.progress.emit('Klargør resultater…', 95)
            self.done.emit(p,d,result)
        except Exception as exc: self.failed.emit(str(exc))

class PdfDocxQualityWindow(QDialog):
    def __init__(self,parent=None):
        super().__init__(parent); self.setWindowTitle('PDF–DOCX Quality Checker'); self.resize(1100,700); self.pdf_path=None; self.docx_path=None; self.findings=[]
        root=QVBoxLayout(self); self.pdf_label=QLabel('Original PDF: ikke valgt'); self.docx_label=QLabel('Konverteret DOCX: ikke valgt');
        row1=QHBoxLayout(); row2=QHBoxLayout(); self.pdf_btn=QPushButton('Vælg PDF'); self.docx_btn=QPushButton('Vælg DOCX'); self.examples_btn=QPushButton('Indlæs eksempelpar'); self.start_btn=QPushButton('Start kontrol'); self.cancel_btn=QPushButton('Annullér'); self.mark_btn=QPushButton('Opret markeret DOCX'); self.open_pdf_btn=QPushButton('Åbn PDF'); self.open_docx_btn=QPushButton('Åbn Word'); self.open_both_btn=QPushButton('Åbn begge'); self.compare_btn=QPushButton('Sammenlign'); self.csv_btn=QPushButton('Eksportér CSV'); self.html_btn=QPushButton('Eksportér HTML'); self.close_btn=QPushButton('Luk')
        self.diagnose_btn=QPushButton('PDF-tekstdiagnose')
        for w in (self.pdf_btn,self.docx_btn,self.examples_btn,self.diagnose_btn,self.start_btn,self.cancel_btn,self.mark_btn): row1.addWidget(w)
        for w in (self.open_pdf_btn,self.open_docx_btn,self.open_both_btn,self.compare_btn,self.csv_btn,self.html_btn,self.close_btn): row2.addWidget(w)
        root.addWidget(self.pdf_label); root.addWidget(self.docx_label); root.addLayout(row1); root.addLayout(row2); comment_row=QHBoxLayout(); comment_row.addWidget(QLabel('Word-kommentarer')); self.comment_mode=QComboBox(); self.comment_mode.addItem('Alle fund','all'); self.comment_mode.addItem('Kun væsentlige fund','important'); self.comment_mode.addItem('Ingen','none'); self.comment_mode.setCurrentIndex(0); comment_row.addWidget(self.comment_mode); comment_row.addWidget(QLabel('Minimumssikkerhed')); self.comment_security=QComboBox(); self.comment_security.addItem('Lav','Lav'); self.comment_security.addItem('Mellem','Mellem'); self.comment_security.addItem('Høj','Høj'); self.comment_security.setCurrentText('Mellem'); comment_row.addWidget(self.comment_security); comment_row.addStretch(); root.addLayout(comment_row); self.comments_check=QCheckBox('Medtag Word-kommentarer'); self.comments_check.setChecked(True); self.comments_check.setToolTip('Fjern markeringen for at deaktivere kommentarer. Rullemenuen styrer hvilke fund der kommenteres.'); root.addWidget(self.comments_check); self.status=QLabel('Vælg PDF og DOCX for at starte.'); self.progress=QProgressBar(); root.addWidget(self.status); root.addWidget(self.progress)
        self.table=QTableWidget(0,6); self.table.setHorizontalHeaderLabels(['PDF-side','DOCX-afsnit','Fejltype','Uddrag','Sikkerhed','Word-markering']); self.table.itemSelectionChanged.connect(self.show_detail); root.addWidget(self.table); self.detail=QPlainTextEdit(); self.detail.setReadOnly(True); root.addWidget(self.detail)
        self.marked_path=None; self.outcomes={}; self.pdf_btn.clicked.connect(self.choose_pdf); self.docx_btn.clicked.connect(self.choose_docx); self.examples_btn.clicked.connect(self.load_examples); self.diagnose_btn.clicked.connect(self.open_diagnosis); self.start_btn.clicked.connect(self.start); self.cancel_btn.clicked.connect(self.cancel_analysis); self.mark_btn.clicked.connect(self.mark_docx); self.open_pdf_btn.clicked.connect(self.open_pdf); self.open_docx_btn.clicked.connect(self.open_docx); self.open_both_btn.clicked.connect(self.open_both); self.compare_btn.clicked.connect(self.compare_documents); self.csv_btn.clicked.connect(self.save_csv); self.html_btn.clicked.connect(self.save_html); self.close_btn.clicked.connect(self.close); self.cancel_btn.setEnabled(False); self.csv_btn.setEnabled(False); self.html_btn.setEnabled(False); self.mark_btn.setEnabled(False); self.open_pdf_btn.setEnabled(False); self.open_docx_btn.setEnabled(False); self.open_both_btn.setEnabled(False); self.compare_btn.setEnabled(False)
    def open_diagnosis(self): self.diagnosis_window=PdfSilentErrorWindow(self); self.diagnosis_window.exec()
    def load_examples(self):
        root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3]))/'data'/'pdf_docx_examples'
        pdf=root/'pdf_docx_example_original.pdf'; docx=root/'pdf_docx_example_converted.docx'
        if not pdf.exists() or not docx.exists(): self.failed('Eksempelparret mangler i den pakkede installation.'); return
        self.pdf_path=str(pdf); self.docx_path=str(docx); self.pdf_label.setText('Original PDF: '+pdf.name); self.docx_label.setText('Konverteret DOCX: '+docx.name); self.start()
    def choose_pdf(self):
        p,_=QFileDialog.getOpenFileName(self,'Vælg PDF','','PDF (*.pdf)');
        if p: self.pdf_path=p; self.pdf_label.setText(f'Original PDF: {Path(p).name}')
    def choose_docx(self):
        p,_=QFileDialog.getOpenFileName(self,'Vælg DOCX','','DOCX (*.docx)');
        if p: self.docx_path=p; self.docx_label.setText(f'Konverteret DOCX: {Path(p).name}')
    def start(self):
        if not self.pdf_path or not self.docx_path: QMessageBox.warning(self,'Mangler filer','Vælg både en PDF og en DOCX.'); return
        self.start_btn.setEnabled(False); self.cancel_btn.setEnabled(True); self.status.setText('Forbereder analyse…'); self.progress.setValue(0); self.pending=None; self.pending_error=None; self.pending_cancelled=False; self.thread=QThread(self); self.worker=_Worker(self.pdf_path,self.docx_path); self.worker.moveToThread(self.thread); self.thread.started.connect(self.worker.run); self.worker.progress.connect(lambda message,value:(self.status.setText(message),self.progress.setValue(value))); self.worker.done.connect(self._worker_done); self.worker.failed.connect(self._worker_failed); self.worker.cancelled.connect(self._worker_cancelled); self.worker.done.connect(self.thread.quit); self.worker.failed.connect(self.thread.quit); self.worker.cancelled.connect(self.thread.quit); self.thread.finished.connect(self._worker_finished); self.thread.finished.connect(self.thread.deleteLater); self.thread.start()
    def _worker_done(self,pdf,docx,findings): self.pending=(pdf,docx,findings)
    def _worker_failed(self,message): self.pending_error=message
    def _worker_cancelled(self): self.pending_cancelled=True
    def _worker_finished(self):
        if self.pending_cancelled: self.analysis_cancelled()
        elif self.pending_error is not None: self.failed(self.pending_error)
        elif self.pending is not None: self.analysis_finished(*self.pending)
    def cancel_analysis(self):
        if hasattr(self,'worker') and self.worker:
            self.worker.cancel_requested=True; self.cancel_btn.setEnabled(False); self.status.setText('Annullerer…')
        else: self.close()
    def analysis_cancelled(self):
        self.status.setText('Kontrol annulleret — ingen resultater blev publiceret.'); self.start_btn.setEnabled(True); self.cancel_btn.setEnabled(False)
    def analysis_finished(self,pdf,docx,findings):
        self.findings=findings; self.pdf_label.setText(f'Original PDF: {pdf.name} ({pdf.page_count} sider)'); self.docx_label.setText(f'Konverteret DOCX: {docx.name} ({docx.paragraph_count} afsnit)'); self.progress.setValue(100); self.status.setText(f'Kontrol gennemført: {len(findings)} fund · markeringer oprettes først efter valg af outputfil.'); self.table.setRowCount(0)
        for f in findings:
            r=self.table.rowCount(); self.table.insertRow(r); labels={'MISSING_TEXT':'Manglende tekst','EXTRA_TEXT':'Ekstra tekst','CHANGED_TEXT':'Ændret tekst','REPEATED_TEXT':'Gentaget tekst'}; mark='Kræver manuel kontrol' if not f.docx_paragraph else 'Ikke oprettet endnu'; vals=[f.pdf_page or '',f.docx_paragraph or '',labels.get(f.category,f.category),(f.pdf_excerpt or f.docx_excerpt)[:240],f.confidence,mark]
            for c,v in enumerate(vals): self.table.setItem(r,c,QTableWidgetItem(str(v)))
        self.start_btn.setEnabled(True); self.cancel_btn.setEnabled(False); self.csv_btn.setEnabled(True); self.html_btn.setEnabled(True); self.mark_btn.setEnabled(True); self.open_pdf_btn.setEnabled(True); self.compare_btn.setEnabled(True)
    def mark_docx(self):
        if not self.docx_path: return
        target,_=QFileDialog.getSaveFileName(self,'Gem markeret DOCX','','DOCX (*.docx)')
        if target:
            mode='none' if not self.comments_check.isChecked() else self.comment_mode.currentData(); outcomes=create_marked_docx_with_status(self.docx_path,target,self.findings,include_comments=self.comments_check.isChecked(),comment_mode=mode,security_threshold=self.comment_security.currentData()); marked=[fid for fid,o in outcomes.items() if o['status'] in (MARKED,ANCHOR_MARKED,ANCHOR_COMMENTED)]; comments=sum(bool(o.get('comment_id')) for o in outcomes.values()); self.marked_path=target; self.open_docx_btn.setEnabled(True); self.open_both_btn.setEnabled(True); manual=sum(o['status']=='MANUAL_REVIEW' for o in outcomes.values()); self.status.setText(f'Markeret DOCX gemt: {len(self.findings)} fund, {len(marked)} verificerede markeringer, {comments} Word-kommentarer, {manual} til manuel kontrol.');
            for row in range(self.table.rowCount()):
                outcome=outcomes[self.findings[row].finding_id]; self.table.item(row,5).setText(('Pink anker + Word-kommentar' if self.findings[row].category=='MISSING_TEXT' else 'Markering + Word-kommentar') if outcome['status']==ANCHOR_COMMENTED else ('Pink anker uden kommentar' if outcome['status']==ANCHOR_MARKED else ('Markeret' if outcome['status']==MARKED else 'Kræver manuel kontrol')))
    def open_pdf(self):
        if not self.pdf_path or not Path(self.pdf_path).exists(): QMessageBox.warning(self,'PDF mangler','Original-PDF-filen findes ikke længere.'); return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(self.pdf_path).resolve())))
    def open_docx(self):
        if not self.marked_path or not Path(self.marked_path).exists(): QMessageBox.information(self,'Markeret DOCX','Opret først en markeret DOCX.'); return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(self.marked_path).resolve())))
    def open_both(self):
        if not self.marked_path or not Path(self.marked_path).exists(): self.mark_docx();
        if self.marked_path and Path(self.marked_path).exists(): self.open_pdf(); self.open_docx(); self.status.setText('Begge dokumenter er åbnet. Brug Windows Snap til side-om-side placering.')
    def compare_documents(self):
        if self.pdf_path and self.docx_path and self.findings: PdfDocxCompareWindow(self.pdf_path,self.docx_path,self.findings,self).exec()
    def failed(self,message): self.status.setText('Fejl under kontrol: '+message); self.start_btn.setEnabled(True); self.cancel_btn.setEnabled(False); QMessageBox.critical(self,'PDF–DOCX-kontrol',message)
    def show_detail(self):
        r=self.table.currentRow()
        if 0 <= r < len(self.findings):
            f=self.findings[r]; self.detail.setPlainText(f'PDF-side: {f.pdf_page}\nDOCX-afsnit: {f.docx_paragraph}\n\nPDF:\n{f.pdf_excerpt}\n\nDOCX:\n{f.docx_excerpt}\n\nAnbefaling: {f.suggested_action}')
    def save_csv(self):
        p,_=QFileDialog.getSaveFileName(self,'Eksportér CSV','','CSV (*.csv)');
        if p: export_csv(self.findings,p,getattr(create_marked_docx_with_status,'last_outcomes',self.outcomes))
    def save_html(self):
        p,_=QFileDialog.getSaveFileName(self,'Eksportér HTML','','HTML (*.html)');
        if p: export_html(self.findings,p,Path(self.pdf_path).name,Path(self.docx_path).name,getattr(create_marked_docx_with_status,'last_outcomes',self.outcomes))
    def closeEvent(self,event):
        if hasattr(self,'worker') and self.worker and self.thread.isRunning():
            self.worker.cancel_requested=True; self.thread.wait(5000)
        event.accept()
