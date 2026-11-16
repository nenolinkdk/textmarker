from pathlib import Path
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush, QPalette
from PySide6.QtWidgets import QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QDialog, QCheckBox, QPlainTextEdit, QSplitter
from textmarker.comparison import compare_csv_files
from textmarker.comparison.reports import export_csv_report, export_html_report
from textmarker.ui.ui_texts import localize_widget_tree

class ComparisonWindow(QDialog):
    def __init__(self,parent=None,file_a=None,file_b=None):
        super().__init__(parent); self.setWindowTitle('Filsammenligning'); self.resize(1050,650); self.file_a=file_a; self.file_b=file_b; self.summary=None
        layout=QVBoxLayout(self); self.kind=QComboBox(); self.kind.addItem('Terminologi','terminology'); self.kind.addItem('Regler','rules'); self.kind.addItem('Ordliste','wordlist'); layout.addWidget(self.kind)
        row=QHBoxLayout(); self.a_label=QLabel('Fil A: ikke valgt'); self.b_label=QLabel('Fil B: ikke valgt'); self.choose_a=QPushButton('Vælg fil A'); self.choose_b=QPushButton('Vælg fil B'); self.examples=QPushButton('Indlæs eksempelpar'); self.compare=QPushButton('Sammenlign filer'); [row.addWidget(x) for x in (self.a_label,self.choose_a,self.b_label,self.choose_b,self.examples,self.compare)]; layout.addLayout(row)
        self.status_filter=QComboBox(); self.status_filter.addItems(['Alle','ADDED','REMOVED','MODIFIED','UNCHANGED','AMBIGUOUS']); self.search=QLineEdit(); self.search.setPlaceholderText('Søg i post eller identitet'); self.visible=QLabel('0 synlige / 0 i resultat'); self.summary_label=QLabel('Filer valgt — sammenligning afventer'); filters=QHBoxLayout(); [filters.addWidget(x) for x in (self.status_filter,self.search,self.visible)]; layout.addWidget(self.summary_label); layout.addLayout(filters)
        self.table=QTableWidget(0,6); self.table.setHorizontalHeaderLabels(['Status','Post','Fil A','Fil B','Ændrede felter','Bemærkning']); self.table.setSortingEnabled(True); self.detail=QPlainTextEdit(); self.detail.setReadOnly(True); self.detail.setPlaceholderText('Vælg en række for at se feltværdier side om side.'); splitter=QSplitter(Qt.Orientation.Vertical); splitter.addWidget(self.table); splitter.addWidget(self.detail); splitter.setStretchFactor(0,3); splitter.setStretchFactor(1,1); layout.addWidget(splitter)
        bottom=QHBoxLayout(); self.csv=QPushButton('Eksportér CSV-rapport'); self.html=QPushButton('Eksportér HTML-rapport'); self.close_button=QPushButton('Luk'); [bottom.addWidget(x) for x in (self.csv,self.html,self.close_button)]; layout.addLayout(bottom); self.csv.setEnabled(False); self.html.setEnabled(False)
        self.choose_a.clicked.connect(lambda: self.choose('a')); self.choose_b.clicked.connect(lambda: self.choose('b')); self.examples.clicked.connect(self.load_examples); self.compare.clicked.connect(self.calculate); self.status_filter.currentTextChanged.connect(self.refresh_table); self.search.textChanged.connect(self.refresh_table); self.table.itemSelectionChanged.connect(self.show_detail); self.csv.clicked.connect(self.save_csv); self.html.clicked.connect(self.save_html); self.close_button.clicked.connect(self.accept)
        if file_a: self.set_file('a',file_a)
        if file_b: self.set_file('b',file_b)
        localize_widget_tree(self)
    def set_file(self,side,path):
        setattr(self,'file_'+side,str(path)); getattr(self,side+'_label').setText(f'Fil {side.upper()}: {Path(path).name}'); self.invalidate()
    def choose(self,side):
        path=QFileDialog.getOpenFileName(self,'Vælg CSV','','CSV (*.csv)')[0]
        if path: self.set_file(side,path)
    def load_examples(self):
        root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3]))/'data'/'comparison_examples'; names={'terminology':('terminology_a.csv','terminology_b.csv'),'rules':('rules_a.csv','rules_b.csv'),'wordlist':('wordlist_a.csv','wordlist_b.csv')}[self.kind.currentData()]; self.set_file('a',root/names[0]); self.set_file('b',root/names[1]); self.calculate()
    def invalidate(self): self.summary=None; self.csv.setEnabled(False); self.html.setEnabled(False); self.visible.setText('0 synlige / 0 i resultat'); self.summary_label.setText('Filer valgt — sammenligning afventer')
    def calculate(self):
        if not self.file_a or not self.file_b: return
        try: self.summary=compare_csv_files(self.file_a,self.file_b,self.kind.currentData()); self.csv.setEnabled(True); self.html.setEnabled(True); self.summary_label.setText(f'Filer valideret og sammenligning gennemført — tilføjet {self.summary.added}, fjernet {self.summary.removed}, ændret {self.summary.modified}, uændret {self.summary.unchanged}, kræver kontrol {self.summary.ambiguous}'); self.refresh_table()
        except Exception as exc: self.invalidate(); self.summary_label.setText(f'Fejl under indlæsning eller sammenligning: {exc}'); self.status_filter.setToolTip(str(exc))
    def refresh_table(self):
        if not self.summary: return
        wanted=self.status_filter.currentText(); query=self.search.text().casefold(); rows=[]
        for result in self.summary.results:
            row=(result.status.value if hasattr(result.status,'value') else str(result.status)); text=' '.join(map(str,result.key))+repr(result.values_a)+repr(result.values_b)
            if wanted!='Alle' and row!=wanted and not (wanted=='AMBIGUOUS' and result.warnings): continue
            if query and query not in text.casefold(): continue
            rows.append((result,row))
        self.table.setSortingEnabled(False); self.table.setRowCount(0); dark=self.palette().color(QPalette.ColorRole.Base).lightness()<128
        for result,row in rows:
            i=self.table.rowCount(); self.table.insertRow(i); values=(row,' | '.join(result.key),self.format_values(result.values_a),self.format_values(result.values_b),'; '.join(result.changed_fields),'; '.join(result.warnings))
            for col,value in enumerate(values):
                item=QTableWidgetItem(value); item.setToolTip(value); item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable); self.table.setItem(i,col,item)
                color={'ADDED':'#315b3b' if dark else '#dcefdc','REMOVED':'#733c3c' if dark else '#f4d6d6','MODIFIED':'#7a4f21' if dark else '#f6d6ad'}.get(row) if col==0 else None
                if color: item.setBackground(QBrush(QColor(color))); item.setForeground(QBrush(QColor('#fff' if dark else '#202020')))
        self.table.setSortingEnabled(True); self.visible.setText(f'{len(rows)} synlige / {len(self.summary.results)} i resultat')
    @staticmethod
    def format_values(values):
        if not values: return '—'
        return '\n'.join(f'{key}: {values[key]}' for key in sorted(values))
    def show_detail(self):
        row=self.table.currentRow()
        if row<0 or not self.summary: return
        identity=self.table.item(row,1).text(); match=next((item for item in self.summary.results if ' | '.join(item.key)==identity),None)
        if not match: return
        fields=sorted(set((match.values_a or {})) | set((match.values_b or {}))); lines=[f'Status: {match.status.value if hasattr(match.status,"value") else match.status}',f'Post: {identity}','']
        for field in fields: lines.append(f'{field}\n  Fil A (reference): {(match.values_a or {}).get(field,"—")}\n  Fil B (ny version): {(match.values_b or {}).get(field,"—")}')
        self.detail.setPlainText('\n'.join(lines))
    def save_csv(self):
        path=QFileDialog.getSaveFileName(self,'Eksportér CSV-rapport','','CSV (*.csv)')[0]
        if path: export_csv_report(self.summary,path)
    def save_html(self):
        path=QFileDialog.getSaveFileName(self,'Eksportér HTML-rapport','','HTML (*.html)')[0]
        if path: export_html_report(self.summary,path,self.file_a,self.file_b)
