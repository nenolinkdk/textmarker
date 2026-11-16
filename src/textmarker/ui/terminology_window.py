from pathlib import Path
import shutil, sys
from uuid import uuid4
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush, QPalette
from PySide6.QtWidgets import QFileDialog, QFormLayout, QHBoxLayout, QInputDialog, QLabel, QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QLineEdit, QComboBox, QVBoxLayout, QWidget, QDialog, QDialogButtonBox, QCheckBox, QPlainTextEdit, QGroupBox, QSizePolicy, QTableWidget, QTableWidgetItem
from textmarker.terminology.repository import Concept, TermEntry, TerminologyRepository, TERM_STATUSES
from textmarker.terminology.csv_io import CANONICAL_FIELDS, canonical_format_text, canonical_mapping, MappingProfileStore, export_csv, import_csv, preview_csv, import_bundled_examples
from textmarker.terminology.sets import compare_sets, export_set_result, load_set_file
from textmarker.terminology.fsm import TerminologyFSM, TerminologyState
from textmarker.ui.ui_texts import localize_widget_tree, message, current_locale
from textmarker.ui.comparison_window import ComparisonWindow

class ConceptTermDialog(QDialog):
    def __init__(self, parent=None, existing_concept=None, concept_label=None):
        super().__init__(parent); self.existing_concept=existing_concept; self.setWindowTitle('Opret nyt begreb' if existing_concept is None else 'Tilføj term til valgt begreb'); form=QFormLayout(self)
        self.term=QLineEdit(); self.language=QLineEdit('da'); self.definition=QPlainTextEdit(); self.definition.setMinimumHeight(80); self.subject=QLineEdit(); self.status=QComboBox(); [self.status.addItem(x,x) for x in sorted(TERM_STATUSES)]
        if existing_concept is None:
            form.addRow('Begreb',self.term)
        else:
            heading=QLabel('Valgt begreb'); value=QLabel(concept_label or str(existing_concept)); value.setToolTip(str(existing_concept)); value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse); form.addRow(heading,value); form.addRow('Ny term',self.term)
        form.addRow('Sprog',self.language)
        if existing_concept is None: form.addRow('Definition',self.definition); form.addRow('Fagområde',self.subject); form.addRow('Projekt',QLineEdit())
        form.addRow('Status',self.status)
        if existing_concept is None:
            buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        else:
            buttons=QDialogButtonBox(); add_button=buttons.addButton('Tilføj term',QDialogButtonBox.ButtonRole.AcceptRole); cancel_button=buttons.addButton('Annullér',QDialogButtonBox.ButtonRole.RejectRole)
        form.addRow(buttons); buttons.accepted.connect(self._accept); buttons.rejected.connect(self.reject); localize_widget_tree(self)
    def _accept(self):
        if not self.term.text().strip() or not self.language.text().strip(): QMessageBox.warning(self,'Manglende oplysninger','Term og sprog er obligatoriske.'); return
        self.accept()

class CsvMappingDialog(QDialog):
    def __init__(self,preview,profiles,parent=None):
        super().__init__(parent); self.setWindowTitle('Map CSV-kolonner'); self.mapping={}; form=QFormLayout(self); options=['(ingen)']+list(preview.headers); self.boxes={}
        automatic = canonical_mapping(preview.headers)
        for field in CANONICAL_FIELDS:
            box=QComboBox(); box.addItems(options); box.setProperty('help_id','terminology.column-mapping'); self.boxes[field]=box
            if field in automatic: box.setCurrentText(automatic[field])
            form.addRow(field,box)
        self.profiles=profiles; self.profile=QComboBox(); self.profile.addItem('(ingen)'); self.profile.addItems(profiles.list()); self.load_profile=QPushButton('Brug profil'); self.save_profile=QPushButton('Gem profil'); self.delete_profile=QPushButton('Slet profil'); row=QHBoxLayout(); [row.addWidget(x) for x in (self.profile,self.load_profile,self.save_profile,self.delete_profile)]; form.addRow('Mapping profile',row); self.load_profile.clicked.connect(self.use_profile); self.save_profile.clicked.connect(self.save); self.delete_profile.clicked.connect(self.delete)
        self.language=QLineEdit(); self.generate=QCheckBox('Generér nye concept IDs'); form.addRow('Standard language (valgfri)',self.language); form.addRow(self.generate); buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel); form.addRow(buttons); buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject)
    def result(self): return ({k:v.currentText() for k,v in self.boxes.items() if v.currentText()!='(ingen)'},self.language.text().strip() or None,self.generate.isChecked())
    def use_profile(self):
        if self.profile.currentText()=='(ingen)': return
        try:
            item=self.profiles.load(self.profile.currentText(),tuple(self.boxes['term'].itemText(i) for i in range(1,self.boxes['term'].count())))
            for field,column in item['mapping'].items(): self.boxes[field].setCurrentText(column)
            if item.get('language'): self.language.setText(item['language'])
        except Exception as exc: QMessageBox.warning(self,message('profile_invalid'),message('profile_invalid')+'\n'+str(exc))
    def save(self):
        name,ok=QInputDialog.getText(self,message('save'),message('save')+':')
        if ok and name:
            mapping,language,_=self.result(); headers=tuple(self.boxes['term'].itemText(i) for i in range(1,self.boxes['term'].count())); self.profiles.save(name,headers,mapping,language); self.profile.addItem(name)
    def delete(self):
        if self.profile.currentText()!='(ingen)' and QMessageBox.question(self,message('confirm'),message('mapping_delete_confirm'))==QMessageBox.StandardButton.Yes: self.profiles.delete(self.profile.currentText()); self.profile.removeItem(self.profile.currentIndex())

class TerminologySetDialog(QDialog):
    def __init__(self,parent=None):
        super().__init__(parent); self.setWindowTitle('Terminologisæt'); self.resize(760,500); self.files=[]; self.result_data=None; self.source_rows={}
        layout=QVBoxLayout(self); layout.addWidget(QLabel('Projekt')); self.project=QLineEdit(); self.project.setPlaceholderText('Valgfrit projektnavn'); layout.addWidget(self.project)
        self.list=QListWidget(); self.list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection); layout.addWidget(self.list); self.list.itemDoubleClicked.connect(lambda _: self.show_source()); actions=QHBoxLayout(); self.add_file=QPushButton('Tilføj CSV'); self.example=QPushButton('Indlæs eksempelsæt'); self.remove=QPushButton('Fjern'); self.view_source=QPushButton('Vis kilde'); self.compare_two=QPushButton('Sammenlign de to'); self.view_source.setEnabled(False); self.compare_two.setEnabled(False); [actions.addWidget(x) for x in (self.add_file,self.example,self.remove,self.view_source,self.compare_two)]; layout.addLayout(actions)
        self.operation=QComboBox(); self.operation.addItem('Foreningsmængde (A ∪ B ∪ C)','union'); self.operation.addItem('Fællesmængde (A ∩ B ∩ C)','intersection'); layout.addWidget(self.operation)
        self.status=QLabel('Vælg én til fem canonical CSV-filer.'); layout.addWidget(self.status); filters=QHBoxLayout(); self.language_filter=QComboBox(); self.language_filter.addItem('Alle sprog',''); self.source_filter=QComboBox(); self.source_filter.addItem('Alle kilder',''); self.conflicts_only=QCheckBox('Kun konflikter'); self.show_all=QPushButton('Vis alle'); [filters.addWidget(x) for x in (self.language_filter,self.source_filter,self.conflicts_only,self.show_all)]; layout.addLayout(filters); self.visible_count=QLabel('0 synlige / 0 i resultat'); layout.addWidget(self.visible_count); self.table=QTableWidget(0,7); self.table.setHorizontalHeaderLabels(['Term','Sprog','Kilder','Antal kilder','Definition','Status','Konflikt']); self.table.setSortingEnabled(True); self.table.setAlternatingRowColors(True); layout.addWidget(self.table); self.compare=QPushButton('Sammenlign glossarer'); self.export=QPushButton('Eksportér resultat'); self.export.setEnabled(False); buttons=QHBoxLayout(); buttons.addWidget(self.compare); buttons.addWidget(self.export); layout.addLayout(buttons)
        self.add_file.clicked.connect(self.choose); self.example.clicked.connect(self.load_examples); self.remove.clicked.connect(self.remove_file); self.view_source.clicked.connect(self.show_source); self.compare_two.clicked.connect(self.compare_selected); self.list.itemSelectionChanged.connect(self.update_selection_buttons); self.compare.clicked.connect(self.calculate); self.export.clicked.connect(self.save_result); self.operation.currentIndexChanged.connect(lambda _: self.calculate() if self.files else None); self.language_filter.currentIndexChanged.connect(self.apply_filters); self.source_filter.currentIndexChanged.connect(self.apply_filters); self.conflicts_only.toggled.connect(self.apply_filters); self.show_all.clicked.connect(self.clear_filters); localize_widget_tree(self)
    def choose(self):
        paths=QFileDialog.getOpenFileNames(self,'Vælg terminologi CSV','','CSV (*.csv)')[0]
        for path in paths:
            if path not in self.files and len(self.files)<5: self.files.append(path)
        self.refresh_files()
    def load_examples(self):
        root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3]))/'data'/'examples'; self.files=[str(root/name) for name in ('terminology_set_a.csv','terminology_set_b.csv','terminology_set_c.csv')]; self.operation.setCurrentIndex(0); self.refresh_files(); self.calculate()
    def remove_file(self):
        if self.list.currentRow()>=0: self.files.pop(self.list.currentRow()); self.refresh_files()
    def update_selection_buttons(self):
        count=len(self.list.selectedItems()); self.view_source.setEnabled(count==1); self.compare_two.setEnabled(count==2)
    def compare_selected(self):
        selected=self.list.selectedItems()
        if len(selected)==2:
            paths=[self.files[self.list.row(item)] for item in selected]; ComparisonWindow(self,paths[0],paths[1]).exec()
    def refresh_files(self):
        self.list.clear(); self.view_source.setEnabled(False); self.source_rows={}
        for path in self.files:
            try: self.list.addItem(f'{Path(path).name} — {len(preview_csv(path).rows)} poster — gyldig')
            except Exception as exc: self.list.addItem(f'{Path(path).name} — ugyldig: {exc}')
        self.status.setText(f'{len(self.files)}/5 kilder valgt — resultat afventer beregning' if self.result_data is None else f'{len(self.files)}/5 kilder valgt — resultat nulstillet')
        self.compare.setEnabled(bool(self.files)); self.export.setEnabled(False)
    def calculate(self):
        try:
            self.source_rows={Path(path).name: load_set_file(path) for path in self.files}; self.result_data=compare_sets(self.files,self.operation.currentData()); self.language_filter.clear(); self.language_filter.addItem('Alle sprog',''); self.language_filter.addItems(sorted({r.language for r in self.result_data.rows})); self.source_filter.clear(); self.source_filter.addItem('Alle kilder',''); self.source_filter.addItems(sorted(self.result_data.source_counts)); self.apply_filters(); self.export.setEnabled(True); self.status.setText(f'{len(self.result_data.rows)} unikke termer, {len(self.result_data.conflicts)} mulige konflikter. Kilder: '+', '.join(f'{k}: {v}' for k,v in self.result_data.source_counts.items()))
        except Exception as exc: self.result_data=None; self.export.setEnabled(False); QMessageBox.critical(self,'Terminologisæt kunne ikke beregnes',str(exc))
    def clear_filters(self):
        self.language_filter.setCurrentIndex(0); self.source_filter.setCurrentIndex(0); self.conflicts_only.setChecked(False)
    def apply_filters(self):
        if not self.result_data: self.visible_count.setText('0 synlige / 0 i resultat'); return
        language=self.language_filter.currentData(); source=self.source_filter.currentData(); conflict_keys={(c['language'],c['term'].casefold()) for c in self.result_data.conflicts}; rows=[]
        for row in self.result_data.rows:
            key=(row.language,row.term.casefold()); sources=self.result_data.source_map.get((row.language,__import__('unicodedata').normalize('NFC',row.term.strip()).casefold()),(row.source,)); is_conflict=key in conflict_keys
            if language and row.language!=language: continue
            if source and source not in sources: continue
            if self.conflicts_only.isChecked() and not is_conflict: continue
            rows.append((row,sources,is_conflict))
        self.table.setSortingEnabled(False); self.table.setRowCount(0)
        for row,sources,is_conflict in rows:
            index=self.table.rowCount(); self.table.insertRow(index); values=(row.term,row.language,'; '.join(sorted(set(sources))),str(len(set(sources))),row.definition,row.status,'Ja' if is_conflict else '')
            dark=self.palette().color(QPalette.ColorRole.Base).lightness()<128
            for column,value in enumerate(values):
                item=QTableWidgetItem(value); item.setToolTip(value); self.table.setItem(index,column,item)
                if is_conflict: item.setBackground(QBrush(QColor('#7a4f21' if dark else '#f6d6ad'))); item.setForeground(QBrush(QColor('#ffffff' if dark else '#202020')))
                elif row.status in ('preferred','admitted'): item.setBackground(QBrush(QColor('#315b3b' if dark else '#dcefdc'))); item.setForeground(QBrush(QColor('#ffffff' if dark else '#202020')))
            if is_conflict:
                details=[c for c in self.result_data.conflicts if c['language']==row.language and c['term'].casefold()==row.term.casefold()]
                explanation='Mulig konflikt. Kontrollér manuelt: '+ ' | '.join(f"{c['type']}: {', '.join(map(str,c['values']))} ({', '.join(c['sources'])})" for c in details)
                for column in range(self.table.columnCount()): self.table.item(index,column).setToolTip(explanation)
        self.table.setSortingEnabled(True); self.visible_count.setText(f'{len(rows)} synlige / {len(self.result_data.rows)} i resultat')
    def save_result(self):
        if not self.result_data: return
        path=QFileDialog.getSaveFileName(self,'Eksportér sammenligning','','CSV (*.csv)')[0]
        if path:
            try: export_set_result(self.result_data,path); QMessageBox.information(self,'Eksport færdig',path)
            except Exception as exc: QMessageBox.critical(self,'Eksport kunne ikke gennemføres',str(exc))
    def show_source(self):
        row=self.list.currentRow()
        if row < 0: return
        name=Path(self.files[row]).name; entries=self.source_rows.get(name)
        if entries is None:
            QMessageBox.warning(self,'Kilde ikke klar','Beregn først resultatet, så den validerede kilde kan vises.'); return
        dialog=QDialog(self); dialog.setWindowTitle(f'Kilde: {name}'); dialog.resize(820,480); layout=QVBoxLayout(dialog); layout.addWidget(QLabel(f'{name} — {len(entries)} poster — skrivebeskyttet'))
        table=QTableWidget(len(entries),5); table.setHorizontalHeaderLabels(['Term','Sprog','Definition','Status','Begrebs-ID']); table.setSortingEnabled(True); table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        for r,entry in enumerate(entries):
            values=(entry.term,entry.language,entry.definition,entry.status,entry.concept_id)
            for c,value in enumerate(values): item=QTableWidgetItem(value); item.setToolTip(value); table.setItem(r,c,item)
        layout.addWidget(table); close=QPushButton('Luk'); close.clicked.connect(dialog.accept); layout.addWidget(close); dialog.exec()

class TerminologyWindow(QMainWindow):
    def __init__(self, database=None):
        super().__init__(); self.setWindowTitle('Terminology'); self.resize(850,600); self.repo=TerminologyRepository(database or Path.home()/'.nenolink'/'terminology.sqlite'); self.profile_store=MappingProfileStore(Path.home()/'.nenolink'/'mapping_profiles.json'); self.current=None; self.fsm=TerminologyFSM()
        self.project_context=QLineEdit(); self.project_context.setPlaceholderText('Valgfri projektkontekst'); self.search=QLineEdit(); self.search.setPlaceholderText('Søg term eller concept ID'); self.language=QLineEdit(); self.subject=QLineEdit(); self.status_filter=QComboBox(); self.status_filter.addItem('Alle',''); [self.status_filter.addItem(x,x) for x in sorted(TERM_STATUSES)]
        self.concepts=QListWidget(); self.terms=QListWidget(); self.empty_state=QLabel(); self.count_status=QLabel(); self.definition=QPlainTextEdit(); self.definition.setMinimumHeight(80); self.subject_edit=QLineEdit(); self.term=QLineEdit(); self.term_language=QLineEdit('da'); self.term_status=QComboBox(); [self.term_status.addItem(x,x) for x in sorted(TERM_STATUSES)]
        self.add_concept=QPushButton('+ Nyt begreb'); self.add_concept.setSizePolicy(QSizePolicy.Policy.Maximum,QSizePolicy.Policy.Fixed); self.save_concept=QPushButton('Gem begreb'); self.delete_concept=QPushButton('Slet begreb'); self.add_term=QPushButton('+ Tilføj term'); self.add_term.setSizePolicy(QSizePolicy.Policy.Maximum,QSizePolicy.Policy.Fixed); self.remove_term=QPushButton('Fjern term'); self.import_button=QPushButton('Importér CSV'); self.example_button=QPushButton('Indlæs eksempeltermer'); self.export_button=QPushButton('Eksportér CSV'); self.format_button=QPushButton('Vis filformat'); self.format_button.setProperty('help_id','terminology.csv-format')
        self.show_all=QPushButton('Vis alle'); self.sets_button=QPushButton('Terminologisæt'); self.compare_files=QPushButton('Filsammenligning'); top=QHBoxLayout(); top.addWidget(self.project_context); top.addWidget(self.search); top.addWidget(self.language); top.addWidget(self.subject); top.addWidget(self.status_filter); top.addWidget(self.show_all); top.addWidget(self.sets_button); top.addWidget(self.compare_files)
        left=QVBoxLayout(); left.addWidget(QLabel('<b>Projekt</b> — valgfri kontekst for søgning og genbrug')); left.addLayout(top); left.addWidget(self.count_status); left.addWidget(self.empty_state); left.addWidget(self.concepts,1); left.addWidget(self.add_concept,0)
        right=QFormLayout(); right.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow); right.addRow(QLabel('<b>Begrebsoplysninger</b>')); right.addRow('Definition',self.definition); right.addRow('Subject field',self.subject_edit); right.addRow(QLabel('<b>Termer og oversættelser</b>')); right.addRow('Term',self.term); right.addRow('Sprog',self.term_language); right.addRow('Status',self.term_status); term_actions=QHBoxLayout(); term_actions.addWidget(self.add_term,0); term_actions.addWidget(self.remove_term,0); term_actions.addStretch(1); right.addRow('',term_actions); self.terms.setMinimumHeight(150); self.terms.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding); right.addRow(self.terms); buttons=QHBoxLayout(); [buttons.addWidget(x) for x in (self.save_concept,self.delete_concept)]; right.addRow(QLabel('<b>Begrebshandlinger</b>')); right.addRow(buttons); bottom=QHBoxLayout(); bottom.addWidget(self.import_button); bottom.addWidget(self.example_button); bottom.addWidget(self.export_button); bottom.addWidget(self.format_button); layout=QVBoxLayout(); columns=QHBoxLayout(); l=QWidget(); l.setLayout(left); r=QWidget(); r.setLayout(right); columns.addWidget(l,1); columns.addWidget(r,2); layout.addLayout(columns); layout.addLayout(bottom); root=QWidget(); root.setLayout(layout); self.setCentralWidget(root); localize_widget_tree(self)
        self.search.textChanged.connect(self.refresh); self.language.textChanged.connect(self.refresh); self.subject.textChanged.connect(self.refresh); self.project_context.textChanged.connect(self.refresh); self.status_filter.currentIndexChanged.connect(self.refresh); self.show_all.clicked.connect(self.clear_filters); self.sets_button.clicked.connect(self.open_sets); self.compare_files.clicked.connect(lambda: ComparisonWindow(self).exec()); self.concepts.currentRowChanged.connect(self.select); self.terms.currentRowChanged.connect(self.select_term); self.add_concept.clicked.connect(self.create); self.save_concept.clicked.connect(self.save); self.delete_concept.clicked.connect(self.delete); self.add_term.clicked.connect(self.add); self.remove_term.clicked.connect(self.remove); self.import_button.clicked.connect(self.import_file); self.example_button.clicked.connect(self.load_examples); self.export_button.clicked.connect(self.export_file); self.format_button.clicked.connect(self.show_format); self.refresh()
    def open_sets(self):
        dialog=TerminologySetDialog(self); dialog.exec()
    def save_example(self):
        source=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3]))/'data'/'examples'/'terminology_import.csv'
        target=QFileDialog.getSaveFileName(self,'Gem eksempel-CSV','terminology_import.csv','CSV (*.csv)')[0]
        if target:
            try: shutil.copy2(source,target); QMessageBox.information(self,'Eksempel gemt',f'Eksemplet er gemt i:\n{target}')
            except Exception as exc: QMessageBox.critical(self,'Eksempel kunne ikke gemmes',str(exc))
    def load_examples(self):
        self.fsm.transition(TerminologyState.LOADING); self.apply_state(); source=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3]))/'data'/'examples'/'terminology_import.csv'
        try:
            result=import_bundled_examples(self.repo,source); self.clear_filters(); self.refresh(); self.concepts.setCurrentRow(0) if self.concepts.count() else None; self.fsm.transition(TerminologyState.READY); self.apply_state(); self.count_status.setText((f'{result["terms"]} eksempeltermer findes allerede. Ingen dubletter oprettet.' if result['existing'] else f'Indlæst: {result["added_terms"]} termer fordelt på {result["added_concepts"]} begreber.')+f' ({result["terms"]} termer / {result["concepts"]} begreber)')
        except Exception as exc:
            self.fsm.transition(TerminologyState.ERROR); self.apply_state(); self.refresh(); QMessageBox.critical(self,'Eksempeldata kunne ikke indlæses',str(exc))
    def apply_state(self):
        busy=self.fsm.state in (TerminologyState.LOADING,TerminologyState.SAVING)
        for button in (self.add_concept,self.save_concept,self.delete_concept,self.add_term,self.remove_term,self.import_button,self.example_button,self.export_button,self.format_button): button.setEnabled(not busy)
        for field in (self.definition,self.subject_edit,self.term,self.term_language,self.term_status): field.setEnabled(not busy)
    def show_format(self):
        dialog=QDialog(self); dialog.setWindowTitle('Terminology — CSV-filformat'); dialog.resize(1000,600); layout=QVBoxLayout(dialog); text=QPlainTextEdit(); text.setReadOnly(True)
        text.setPlainText(canonical_format_text()); layout.addWidget(text); buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Close); buttons.rejected.connect(dialog.reject); layout.addWidget(buttons); dialog.exec()
    def clear_filters(self):
        for widget in (self.project_context,self.search,self.language,self.subject): widget.clear()
        self.status_filter.setCurrentIndex(0); self.refresh()
    def refresh(self, preferred_concept=None):
        self.concepts.clear(); seen=[]
        for term in self.repo.search(expression=self.search.text(),language=self.language.text() or None,subject=self.subject.text() or None,status=self.status_filter.currentData() or None,project_id=self.project_context.text().strip() or None):
            if term.concept_id not in seen:
                seen.append(term.concept_id); entries=self.repo.terms_for_concept(term.concept_id); label=next((x.term for x in entries if x.language==current_locale()), entries[0].term if entries else term.concept_id); item=QListWidgetItem(f'{label} — {term.concept_id}'); item.setData(Qt.ItemDataRole.UserRole,term.concept_id); self.concepts.addItem(item)
        total=len(self.repo.search())
        self.count_status.setText(f'{len(seen)} begreber / {len(self.repo.search(concept_id=None))} termer' if seen else '')
        self.empty_state.setText('' if seen else ('Ingen termer endnu. Indlæs eksempeltermer, importér din egen CSV-fil, eller opret en term manuelt.' if total == 0 else 'Ingen resultater med de valgte filtre. Klik Vis alle for at nulstille filtrene.'))
        self.empty_state.setVisible(not seen)
    def select(self,index):
        if index<0: return
        self.current=self.concepts.item(index).data(Qt.ItemDataRole.UserRole); concept=self.repo.get_concept(self.current); self.definition.setPlainText(concept.definition); self.subject_edit.setText(concept.subject_field); self.terms.clear(); entries=self.repo.terms_for_concept(self.current)
        for t in entries:
            item=QListWidgetItem(f'{t.term} [{t.language}] — {t.status}'); item.setData(Qt.ItemDataRole.UserRole,t.term_id); self.terms.addItem(item)
        if entries: self.terms.setCurrentRow(0)
    def select_term(self,index):
        if index<0 or not self.current: return
        try:
            t=self.repo.get_term(self.terms.item(index).data(Qt.ItemDataRole.UserRole)); self.term.setText(t.term); self.term_language.setText(t.language); self.term_status.setCurrentIndex(self.term_status.findData(t.status))
        except KeyError: pass
    def create(self):
        dialog=ConceptTermDialog(self)
        if dialog.exec()!=QDialog.DialogCode.Accepted: return
        try:
            self.fsm.transition(TerminologyState.EDITING); self.fsm.transition(TerminologyState.SAVING); cid='concept_'+uuid4().hex; tid='term_'+uuid4().hex; definition=dialog.definition.toPlainText() if hasattr(dialog.definition,'toPlainText') else dialog.definition.text(); self.repo.create_concept(Concept(cid,definition=definition,subject_field=dialog.subject.text())); self.repo.add_term(TermEntry(tid,cid,dialog.language.text(),dialog.term.text(),dialog.status.currentData())); self.fsm.transition(TerminologyState.READY); self.clear_filters(); self.refresh(cid); self._select_concept(cid); self.count_status.setText(f'Oprettet begreb {dialog.term.text()} med term {dialog.term.text()} ({dialog.language.text()}).')
        except Exception as exc:
            if self.fsm.state in (TerminologyState.EDITING,TerminologyState.SAVING): self.fsm.transition(TerminologyState.ERROR)
            QMessageBox.critical(self,'Begreb kunne ikke oprettes',str(exc))
    def save(self):
        if not self.current: return
        c=self.repo.get_concept(self.current); self.repo.update_concept(Concept(c.concept_id,self.definition.toPlainText(),self.subject_edit.text(),c.notes,c.client_id,c.project_id,c.source_reference,c.created_at,c.updated_at)); self.refresh(self.current)
    def delete(self):
        if self.current and QMessageBox.question(self,'Bekræft','Slet valgt concept og alle termer?')==QMessageBox.StandardButton.Yes: self.repo.delete_concept(self.current); self.current=None; self.refresh()
    def _select_concept(self, concept_id):
        for i in range(self.concepts.count()):
            if self.concepts.item(i).data(Qt.ItemDataRole.UserRole)==concept_id: self.concepts.setCurrentRow(i); return
    def add(self):
        if not self.current: QMessageBox.warning(self,'Intet begreb valgt','Vælg først et begreb i listen.'); return
        concept_id=self.current
        concept=self.repo.get_concept(concept_id); entries=self.repo.terms_for_concept(concept_id); label=entries[0].term if entries else concept_id
        dialog=ConceptTermDialog(self,concept_id,label)
        if dialog.exec()!=QDialog.DialogCode.Accepted: return
        try:
            self.fsm.transition(TerminologyState.EDITING); self.fsm.transition(TerminologyState.SAVING); term_id='term_'+uuid4().hex; self.repo.add_term(TermEntry(term_id,concept_id,dialog.language.text(),dialog.term.text(),dialog.status.currentData())); self.fsm.transition(TerminologyState.READY); self.refresh(concept_id); self._select_concept(concept_id); self.terms.setCurrentRow(next((i for i in range(self.terms.count()) if self.terms.item(i).data(Qt.ItemDataRole.UserRole)==term_id),0)); self.count_status.setText(f'Term tilføjet: {dialog.term.text()} [{dialog.language.text()}].')
        except Exception as exc:
            if self.fsm.state in (TerminologyState.EDITING,TerminologyState.SAVING): self.fsm.transition(TerminologyState.ERROR)
            QMessageBox.critical(self,'Term kunne ikke gemmes',str(exc))
    def remove(self):
        if not self.current or not self.terms.currentItem(): return
        if QMessageBox.question(self,'Bekræft','Fjern valgt term?')!=QMessageBox.StandardButton.Yes: return
        text=self.terms.currentItem().text().split(' [',1)[0]; matches=[t for t in self.repo.terms_for_concept(self.current) if t.term==text];
        if matches: self.repo.remove_term(matches[0].term_id); self.select(self.concepts.currentRow())
    def import_file(self):
        path=QFileDialog.getOpenFileName(self,'Importér terminology CSV','','CSV (*.csv)')[0]
        if not path: return
        try:
            preview=preview_csv(path); dialog=CsvMappingDialog(preview,self.profile_store,self)
            if dialog.exec()!=QDialog.DialogCode.Accepted: return
            mapping,language,generate=dialog.result(); errors=[]
            if not mapping.get('concept_id') and not generate: errors.append('Map concept_id eller vælg generering af IDs')
            if not mapping.get('term'): errors.append('term skal mappes')
            if errors:
                if not mapping.get('concept_id') and not generate:
                    raise ValueError('Programmet kunne ikke finde kolonnen med begrebs-ID. Kontrollér CSV-filens kolonneoverskrifter, eller vælg kolonnen manuelt.')
                raise ValueError('Programmet kunne ikke finde kolonnen med termer. Kontrollér CSV-filens kolonneoverskrifter, eller vælg kolonnen manuelt.')
            result=import_csv(self.repo,path,mapping,language,generate); self.clear_filters(); self.refresh();
            if self.concepts.count(): self.concepts.setCurrentRow(0)
            QMessageBox.information(self,'Import færdig',f'Import gennemført: {result["terms"]} termer fordelt på {result["concepts"]} begreber.')
        except Exception as exc: QMessageBox.critical(self,message('import_failed'),message('import_failed')+'\n'+str(exc))
    def export_file(self):
        path=QFileDialog.getSaveFileName(self,'Eksportér terminology CSV','','CSV (*.csv)')[0]
        if path:
            try: export_csv(self.repo,path,language=self.language.text() or None,subject=self.subject.text() or None,status=self.status_filter.currentData() or None); QMessageBox.information(self,'Eksport færdig',path)
            except Exception as exc: QMessageBox.critical(self,message('export_failed'),message('export_failed')+'\n'+str(exc))
