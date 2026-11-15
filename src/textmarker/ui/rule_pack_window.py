from pathlib import Path
import sys
from dataclasses import replace
from PySide6.QtWidgets import QFileDialog,QFormLayout,QHBoxLayout,QLabel,QLineEdit,QListWidget,QMainWindow,QMessageBox,QPushButton,QTableWidget,QTableWidgetItem,QVBoxLayout,QWidget,QPlainTextEdit,QDialog,QDialogButtonBox
from textmarker.multilingual.rule_packs import RulePackStore
from textmarker.multilingual.project import ProjectStore
from textmarker.ui.ui_texts import localize_widget_tree

class RulePackWindow(QMainWindow):
    def __init__(self, store_root=None):
        super().__init__(); self.setWindowTitle('Glossaries & Rules — v0.5'); self.resize(1000,700); self.store=RulePackStore(store_root or Path.home()/'.nenolink'/'rule_packs')
        self.intro=QLabel('Administrér regelpakker til sproglig kontrol, terminologi og oversættelsesrevision. Importér eller opret regler, kontrollér dem, og knyt dem til et projekt.'); self.intro.setWordWrap(True); self.search=QLineEdit(); self.search.setPlaceholderText('Søg i regler…'); self.packs=QListWidget(); self.packs.setSelectionMode(QListWidget.MultiSelection); self.table=QTableWidget(0,7); self.table.setHorizontalHeaderLabels(['Rule ID','Source → Target','Expression','Category','Severity','Active','Pack']); self.table.currentCellChanged.connect(self.show_details); self.details=QPlainTextEdit(); self.details.setReadOnly(True); self.details.setPlaceholderText('Vælg en regel for at se detaljer.')
        self.import_button=QPushButton('Importér CSV'); self.example_button=QPushButton('Indlæs eksempelregler'); self.format_button=QPushButton('Vis filformat'); self.toggle_button=QPushButton('Aktivér/deaktivér valgt'); self.remove_button=QPushButton('Fjern valgt regel'); self.project=QLineEdit(); self.project.setPlaceholderText('Vælg projektprofil…'); self.project_button=QPushButton('Vælg eller opret projektprofil'); self.assign_button=QPushButton('Tilknyt valgte regelpakker til projekt'); self.status=QLabel()
        self.search.textChanged.connect(self.refresh); self.packs.currentTextChanged.connect(self.refresh); self.import_button.clicked.connect(self.import_csv); self.example_button.clicked.connect(self.load_examples); self.format_button.clicked.connect(self.show_format); self.toggle_button.clicked.connect(self.toggle_rule); self.remove_button.clicked.connect(self.remove_rule); self.project_button.clicked.connect(self.choose_project); self.assign_button.clicked.connect(self.assign_project)
        left=QVBoxLayout(); left.addWidget(QLabel('Regelpakker')); left.addWidget(self.packs); left.addWidget(self.example_button); left.addWidget(self.import_button); right=QVBoxLayout(); right.addWidget(self.intro); right.addWidget(self.search); right.addWidget(self.table); right.addWidget(self.details); actions=QHBoxLayout(); [actions.addWidget(x) for x in (self.toggle_button,self.remove_button,self.format_button)]; right.addLayout(actions); form=QFormLayout(); form.addRow('Projekt',self.project); form.addRow('',self.project_button); form.addRow('',self.assign_button); right.addLayout(form); right.addWidget(self.status); body=QHBoxLayout(); l=QWidget(); l.setLayout(left); r=QWidget(); r.setLayout(right); body.addWidget(l,1); body.addWidget(r,3); root=QWidget(); root.setLayout(body); self.setCentralWidget(root); localize_widget_tree(self); self.refresh_packs()
    def _example_path(self): return Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3]))/'data'/'examples'/'canonical_rule_pack.csv'
    def refresh_packs(self): self.packs.clear(); self.packs.addItems([p.stem for p in self.store.list()]); self.refresh()
    def refresh(self):
        self.table.setRowCount(0); self.details.clear()
        if not self.packs.currentItem(): self.status.setText(f'{len(self.store.list())} regelpakker / 0 regler / 0 aktive'); return
        try: pack=self.store.load(self.packs.currentItem().text())
        except Exception as exc: self.status.setText(str(exc)); return
        q=self.search.text().casefold(); rows=[r for r in pack.rules if not q or any(q in str(v).casefold() for v in (r.rule_id,r.expression,r.category,r.severity))]; self.table.setRowCount(len(rows))
        for i,r in enumerate(rows):
            for j,v in enumerate([r.rule_id,f'{r.source_language} → {r.target_language}',r.expression,r.category,r.severity,'Ja' if r.enabled else 'Nej',pack.pack_id]): self.table.setItem(i,j,QTableWidgetItem(str(v)))
        self.status.setText(f'{len(self.store.list())} regelpakker / {len(pack.rules)} regler / {sum(1 for r in pack.rules if r.enabled)} aktive' + (' / demonstrationsdata' if pack.pack_id=='demo-pack' else ''))
    def show_details(self,row,*args):
        if row<0 or not self.packs.currentItem() or not self.table.item(row,0): return
        pack=self.store.load(self.packs.currentItem().text()); rid=self.table.item(row,0).text(); rule=next((r for r in pack.rules if r.rule_id==rid),None)
        if rule: self.details.setPlainText(f'Regel-ID: {rule.rule_id}\nSprogpar: {rule.source_language} → {rule.target_language}\nUdtryk: {rule.expression}\nKategori: {rule.category}\nAlvorlighed: {rule.severity}\nAktiv: {rule.enabled}\n\nForklaring: {rule.explanation}\nForslag: {rule.suggested_review}')
    def load_examples(self):
        try:
            result=self.store.import_example(self._example_path()); self.refresh_packs(); matches=[self.packs.item(i) for i in range(self.packs.count()) if self.packs.item(i).text()==result['pack'].pack_id]; self.packs.setCurrentItem(matches[0]) if matches else None; self.status.setText(('Eksempelreglerne findes allerede' if not result['added'] else 'Eksempelregler indlæst')+f': {result["rules"]} regler, demonstrationsdata.')
        except Exception as exc: QMessageBox.critical(self,'Eksempelregler kunne ikke indlæses',str(exc))
    def import_csv(self):
        path=QFileDialog.getOpenFileName(self,'Importér regel-CSV',filter='CSV (*.csv)')[0]
        if path:
            try: self.store.import_csv(path,Path(path).stem,Path(path).stem); self.refresh_packs()
            except Exception as exc: QMessageBox.critical(self,'Import fejlede',str(exc))
    def show_format(self):
        dialog=QDialog(self); dialog.setWindowTitle('Regelpakke — CSV-format'); text=QPlainTextEdit(); text.setReadOnly(True); text.setPlainText('Canonical rule pack: rule_pack_id, rule_pack_version, rule_id, source_language, target_language, expression, category, severity, explanation, suggested_review, enabled\n\nAlle 11 kolonner kræves. enabled er true/false. severity er low, medium, high eller critical. Translation Risk-CSV og DA-interference-CSV har andre schemas og kan ikke blandes med canonical rule packs. Glossary-filer skal importeres via deres eget format.'); layout=QVBoxLayout(dialog); layout.addWidget(text); close=QDialogButtonBox(QDialogButtonBox.StandardButton.Close); close.rejected.connect(dialog.reject); layout.addWidget(close); dialog.exec()
    def toggle_rule(self):
        if not self.packs.currentItem() or self.table.currentRow()<0: return
        pack=self.store.load(self.packs.currentItem().text()); rid=self.table.item(self.table.currentRow(),0).text(); rule=next(r for r in pack.rules if r.rule_id==rid); self.store.update_rule(pack.pack_id,replace(rule,enabled=not rule.enabled)); self.refresh()
    def remove_rule(self):
        if self.packs.currentItem() and self.table.currentRow()>=0: self.store.remove_rule(self.packs.currentItem().text(),self.table.item(self.table.currentRow(),0).text()); self.refresh()
    def choose_project(self):
        path=QFileDialog.getOpenFileName(self,'Vælg projektprofil','', 'JSON (*.json)')[0]
        if path: self.project.setText(path); self.status.setText(f'Projektprofil valgt: {Path(path).name}')
    def assign_project(self):
        ids=[i.text() for i in self.packs.selectedItems()]
        if not ids or not self.project.text(): self.status.setText('Vælg regelpakker og en projektprofil.'); return
        try: ProjectStore(self.project.text()).associate_rule_packs(ids); self.status.setText(f'{len(ids)} regelpakker knyttet til projektet. Dette starter ikke en scanning.')
        except Exception as exc: QMessageBox.critical(self,'Projektkobling fejlede',str(exc))
