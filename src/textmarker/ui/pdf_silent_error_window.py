from pathlib import Path
import sys
from PySide6.QtCore import QObject,QThread,Signal,Slot,QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QFileDialog,QProgressBar,QTableWidget,QTableWidgetItem,QPlainTextEdit,QComboBox,QMessageBox
from textmarker.pdf_silent_errors import diagnose_pdf
from textmarker.pdf_silent_errors.reports import export_csv,export_html
from textmarker.ui.ui_texts import current_locale

T={'da':{'title':'PDF-tekstdiagnose','choose':'Vælg PDF','start':'Start analyse','cancel':'Afbryd','open':'Åbn original PDF','csv':'Eksportér CSV','html':'Eksportér HTML','reset':'Nulstil','ready':'Vælg en PDF-fil.','help':'En PDF kan indeholde tekst, der ikke udtrækkes korrekt, selv om dokumentet ser normalt ud. To udtræksmetoder sammenlignes. Fund er advarsler, ikke nødvendigvis fejl.','none':'Ingen registrerede problemer','all':'Alle fund','important':'Væsentlige fund','parser':'Parseruenigheder','layer':'Tekstlagsproblemer','chars':'Tegnproblemer','order':'Læserækkefølge','repeat':'Gentagelser','errors':'Parserfejl'},'en':{'title':'PDF text diagnosis','choose':'Choose PDF','start':'Start analysis','cancel':'Cancel','open':'Open original PDF','csv':'Export CSV','html':'Export HTML','reset':'Reset','ready':'Choose a PDF file.','help':'A PDF may contain text that is not extracted correctly even when it looks normal. Two extraction methods are compared. Findings are warnings, not necessarily document errors.','none':'No registered problems','all':'All findings','important':'Significant findings','parser':'Parser disagreements','layer':'Text-layer problems','chars':'Character problems','order':'Reading order','repeat':'Repetitions','errors':'Parser errors'},'fr':{'title':'Diagnostic du texte PDF','choose':'Choisir un PDF','start':'Lancer l’analyse','cancel':'Annuler','open':'Ouvrir le PDF original','csv':'Exporter CSV','html':'Exporter HTML','reset':'Réinitialiser','ready':'Choisissez un fichier PDF.','help':'Un PDF peut contenir du texte mal extrait même s’il semble normal. Deux méthodes sont comparées. Les résultats sont des avertissements.','none':'Aucun problème enregistré','all':'Tous les résultats','important':'Résultats importants','parser':'Désaccords des parseurs','layer':'Problèmes de couche texte','chars':'Problèmes de caractères','order':'Ordre de lecture','repeat':'Répétitions','errors':'Erreurs du parseur'}}
for k,v in list(T['en'].items()):
    T.setdefault('sv',T['en'].copy());T.setdefault('nb',T['en'].copy());T.setdefault('de',T['en'].copy())

class _Worker(QObject):
    done=Signal(object); progress=Signal(str,int,int); failed=Signal(str)
    def __init__(self,path): super().__init__(); self.path=path; self.cancelled=False
    @Slot()
    def run(self):
        try: self.done.emit(diagnose_pdf(self.path,lambda:self.cancelled,lambda s,c,t:self.progress.emit(s,c,t)))
        except Exception as e: self.failed.emit(str(e))

class PdfSilentErrorWindow(QDialog):
    def __init__(self,parent=None):
        super().__init__(parent); self.locale=current_locale(); self.tr=T.get(self.locale,T['en']); self.setWindowTitle(self.tr['title']); self.resize(1100,760); self.path=None; self.result=None
        root=QVBoxLayout(self); self.help=QLabel(self.tr['help']); self.help.setWordWrap(True); root.addWidget(self.help); self.file=QLabel(self.tr['ready']); root.addWidget(self.file)
        buttons=QHBoxLayout(); self.choose=QPushButton(self.tr['choose']); self.start=QPushButton(self.tr['start']); self.cancel=QPushButton(self.tr['cancel']); self.open=QPushButton(self.tr['open']); self.csv=QPushButton(self.tr['csv']); self.html=QPushButton(self.tr['html']); self.reset=QPushButton(self.tr['reset']); [buttons.addWidget(x) for x in (self.choose,self.start,self.cancel,self.open,self.csv,self.html,self.reset)]; root.addLayout(buttons)
        self.filter=QComboBox(); self.filter.addItem(self.tr['all'],None); self.filter.addItem(self.tr['important'],'important'); self.filter.addItem(self.tr['parser'],'PARSER_DISAGREEMENT'); self.filter.addItem(self.tr['layer'],'layer'); self.filter.addItem(self.tr['chars'],'UNICODE_ANOMALY'); self.filter.addItem(self.tr['order'],'READING_ORDER_RISK'); self.filter.addItem(self.tr['repeat'],'POSSIBLE_DUPLICATE_TEXT'); self.filter.addItem(self.tr['errors'],'PARSER_ERROR'); root.addWidget(self.filter)
        self.progress=QProgressBar(); self.status=QLabel(self.tr['ready']); root.addWidget(self.status); root.addWidget(self.progress); self.summary=QLabel(); root.addWidget(self.summary); self.table=QTableWidget(0,6); self.table.setHorizontalHeaderLabels(['Fund-ID','Side','Kategori','Alvorlighed','Evidens','Anbefalet handling']); root.addWidget(self.table); self.detail=QPlainTextEdit(); self.detail.setReadOnly(True); root.addWidget(self.detail)
        self.choose.clicked.connect(self.choose_file); self.start.clicked.connect(self.run_analysis); self.cancel.clicked.connect(self.cancel_analysis); self.open.clicked.connect(self.open_file); self.csv.clicked.connect(self.export_csv); self.html.clicked.connect(self.export_html); self.reset.clicked.connect(self.reset_view); self.filter.currentIndexChanged.connect(self.populate); self.table.itemSelectionChanged.connect(self.show_detail); self.cancel.setEnabled(False); self.start.setEnabled(False); self.open.setEnabled(False); self.csv.setEnabled(False); self.html.setEnabled(False)
    def choose_file(self):
        p,_=QFileDialog.getOpenFileName(self,self.tr['choose'],'','PDF (*.pdf)');
        if p: self.path=p; self.file.setText(f'{Path(p).name} · {Path(p).stat().st_size:,} bytes'); self.start.setEnabled(True); self.status.setText(self.tr['ready'])
    def run_analysis(self):
        if not self.path:return
        self.start.setEnabled(False); self.cancel.setEnabled(True); self.csv.setEnabled(False); self.html.setEnabled(False); self.progress.setRange(0,0); self.status.setText('Analyserer…'); self.thread=QThread(self); self.worker=_Worker(self.path); self.worker.moveToThread(self.thread); self.thread.started.connect(self.worker.run); self.worker.progress.connect(lambda s,c,t:self.status.setText(s)); self.worker.done.connect(self.finished); self.worker.failed.connect(self.failed); self.worker.done.connect(self.thread.quit); self.worker.failed.connect(self.thread.quit); self.thread.start()
    def cancel_analysis(self): self.worker.cancelled=True; self.status.setText('Afbryder…'); self.cancel.setEnabled(False)
    def finished(self,result):
        self.result=result; self.progress.setRange(0,100); self.progress.setValue(100 if result.status=='complete' else 0); self.cancel.setEnabled(False); self.start.setEnabled(True); self.open.setEnabled(True); self.csv.setEnabled(bool(result.findings)); self.html.setEnabled(bool(result.findings)); pages=len({f.page_number for f in result.findings if f.page_number}); self.summary.setText(f'Sider: {result.page_count} · Analyseret: {result.analyzed_pages} · Fund-sider: {pages} · Parseruenighed: {result.parser_disagreement_pages} · Tekstlag: {result.text_layer_problem_pages} · Tid: {result.duration_ms:.1f} ms · Status: {result.status}'); self.status.setText(self.tr['none'] if result.status=='complete' and not result.findings else result.status); self.populate()
    def populate(self):
        if not self.result:return
        cat=self.filter.currentData(); fs=[f for f in self.result.findings if cat is None or f.category.value==cat or (cat=='important' and f.severity.value in ('error','warning')) or (cat=='layer' and f.category.value in ('EMPTY_TEXT_LAYER','LOW_TEXT_DENSITY','POSSIBLE_OCR_REQUIRED'))]
        self.table.setRowCount(0)
        for f in fs:
            r=self.table.rowCount(); self.table.insertRow(r); vals=[f.finding_id,f.page_number,f.category.value,f.severity.value,f.evidence,f.manual_check]
            for c,v in enumerate(vals): self.table.setItem(r,c,QTableWidgetItem(str(v)))
    def show_detail(self):
        r=self.table.currentRow();
        if r<0 or not self.result:return
        fid=self.table.item(r,0).text(); f=next((x for x in self.result.findings if x.finding_id==fid),None)
        if f:self.detail.setPlainText(f'Fund-ID: {f.finding_id}\nSide: {f.page_number}\nBegrundelse: {f.rationale}\n\nPyMuPDF:\n{f.primary_excerpt or "(intet udtræk)"}\n\npypdf:\n{f.secondary_excerpt or "(intet udtræk)"}\n\n{f.manual_check}')
    def open_file(self):
        if self.path: QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(self.path).resolve())))
    def export_csv(self):
        p,_=QFileDialog.getSaveFileName(self,self.tr['csv'],'','CSV (*.csv)');
        if p: export_csv(self.result,p)
    def export_html(self):
        p,_=QFileDialog.getSaveFileName(self,self.tr['html'],'','HTML (*.html)');
        if p: export_html(self.result,p)
    def reset_view(self): self.result=None; self.path=None; self.file.setText(self.tr['ready']); self.summary.clear(); self.table.setRowCount(0); self.detail.clear(); self.start.setEnabled(False); self.open.setEnabled(False); self.csv.setEnabled(False); self.html.setEnabled(False); self.status.setText(self.tr['ready'])
    def failed(self,msg): self.result=None; self.progress.setRange(0,100); self.status.setText('Fejl: '+msg); self.start.setEnabled(True); self.cancel.setEnabled(False); QMessageBox.critical(self,self.tr['title'],msg)
