from pathlib import Path
import sys
from PySide6.QtCore import Qt, QSettings, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication,QComboBox,QFormLayout,QHBoxLayout,QLabel,QListWidget,QLineEdit,QMainWindow,QPushButton,QScrollArea,QSplitter,QStackedWidget,QVBoxLayout,QWidget,QSizePolicy
from textmarker.ui.main_window import MainWindow as TextMarkerWindow
from textmarker.risk_gui_entry import RiskWindow
from textmarker.ui.word_index_window import WordIndexWindow
from textmarker.ui.inventory_window import InventoryWindow
from textmarker.ui.da_interference_window import DAInterferenceWindow
from textmarker.multilingual.languages import LANGUAGES, language_name
from textmarker.multilingual.localization import Translator
from textmarker.multilingual.project import ProjectProfile, ProjectStore
from textmarker.ui.rule_pack_window import RulePackWindow
from textmarker.ui.prompt_library_window import PromptLibraryWindow
from textmarker.ui.project_workflow import ProjectWorkflow
from textmarker.ui.tutorial import FirstRunTutorial
from textmarker.ui.terminology_window import TerminologyWindow
from textmarker.ui.module_introduction import ModuleIntroduction
from textmarker.ui.ui_texts import set_current_locale
from textmarker.ui.prompt_builder_window import PromptBuilderWindow
from textmarker.ui.csv_library_window import CsvExampleLibraryWindow
from textmarker.ui.comparison_window import ComparisonWindow
from textmarker.ui.pdf_docx_quality_window import PdfDocxQualityWindow
from textmarker.ui.pdf_silent_error_window import PdfSilentErrorWindow
from textmarker.ui.translation_lookup_window import TranslationLookupWindow
from textmarker.version import WINDOW_TITLE, APP_VERSION
WordIndexPlaceholder = WordIndexWindow
_SHELL_TEXT={'da':{'ui':'Grænsefladesprog','hide':'Skjul hjælp','show':'Vis hjælp','context':'Vælg en funktion i navigationen.','dashboard':'Åbn projektindstillinger'},'sv':{'ui':'Gränssnittsspråk','hide':'Dölj hjälp','show':'Visa hjälp','context':'Välj en funktion i navigationen.','dashboard':'Öppna projektinställningar'},'nb':{'ui':'Grensesnittspråk','hide':'Skjul hjelp','show':'Vis hjelp','context':'Velg en funksjon i navigasjonen.','dashboard':'Åpne prosjektinnstillinger'},'en':{'ui':'Interface language','hide':'Hide help','show':'Show help','context':'Choose a function in navigation.','dashboard':'Open project settings'},'de':{'ui':'Oberflächensprache','hide':'Hilfe ausblenden','show':'Hilfe anzeigen','context':'Wählen Sie eine Funktion in der Navigation.','dashboard':'Projekteinstellungen öffnen'},'fr':{'ui':'Langue de l’interface','hide':'Masquer l’aide','show':'Afficher l’aide','context':'Choisissez une fonction dans la navigation.','dashboard':'Ouvrir les paramètres du projet'}}
_NAV_DA=['Overblik','Projektworkflow','Tekstmarkering','PDF–DOCX-kontrol','Oversættelsesrisici','Sproginterferens','Ordfrekvens','Filinventar','Terminologi','Oversættelsesordliste','Ordlister og regler','Promptbibliotek','Indstillinger','Hjælp']
_NAV_INTERNAL=['Dashboard','Project Workflow','Text Marker','PDF-DOCX Check','Translation Risk Scanner','Language Interference Scanner','Word Index','File Inventory','Terminology','Translation Lookup','Glossaries & Rules','Prompt Library','Settings','Help']
_NAV_LOCALE={'sv':['Översikt','Projektarbetsflöde','Textmarkering','PDF–DOCX-kontroll','Översättningsrisker','Språkinterferens','Ordfrekvens','Filinventering','Terminologi','Översättningsordlista','Ordlistor och regler','Promptbibliotek','Inställningar','Hjälp'],'nb':['Oversikt','Prosjektarbeidsflyt','Tekstmarkering','PDF–DOCX-kontroll','Oversettelsesrisiko','Språkinterferens','Ordfrekvens','Filinventar','Terminologi','Oversettelsesordliste','Ordlister og regler','Promptbibliotek','Innstillinger','Hjelp'],'en':_NAV_INTERNAL,'de':['Übersicht','Projektworkflow','Textmarkierung','PDF–DOCX-Prüfung','Übersetzungsrisiken','Sprachinterferenz','Wortindex','Dateiinventar','Terminologie','Übersetzungswörterbuch','Glossare und Regeln','Promptbibliothek','Einstellungen','Hilfe'],'fr':['Tableau de bord','Flux du projet','Marquage du texte','Contrôle PDF–DOCX','Risques de traduction','Interférence linguistique','Index des mots','Inventaire des fichiers','Terminologie','Glossaire de traduction','Glossaires et règles','Bibliothèque de prompts','Paramètres','Aide']}
_NAV_PAGE_IDS=['dashboard','workflow','textmarker','pdf_docx','risk','interference','word_index','inventory','terminology','translation_lookup','rules','prompts','settings','help']
def _nav_labels(locale): return _NAV_DA if locale=='da' else _NAV_LOCALE.get(locale,_NAV_INTERNAL)

class AppShell(QMainWindow):
    def __init__(self):
        super().__init__(); self.translator=Translator(QSettings('Nenolink','TextTools').value('ui_locale','da')); set_current_locale(self.translator.locale); self.modules={}; self.setWindowTitle(WINDOW_TITLE); self.resize(1180,700); self.setMinimumSize(960,540)
        self.factories={'Text Marker':TextMarkerWindow,'Translation Risk Scanner':RiskWindow,'Language Interference Scanner':DAInterferenceWindow,'Word Index':WordIndexWindow,'File Inventory':InventoryWindow,'PDF-DOCX Quality Checker':PdfDocxQualityWindow}
        self.nav=QListWidget(); self.nav.setFixedWidth(220); self.nav.addItems(_nav_labels(self.translator.locale)); self.nav.currentRowChanged.connect(self.select_page)
        self.pages=QStackedWidget(); self.context=QLabel(); self.context.setWordWrap(True); self.context.setMinimumWidth(220); self.context.setMaximumWidth(300); self.context.setText(_SHELL_TEXT.get(self.translator.locale,_SHELL_TEXT['en'])['context']); self.context_toggle=QPushButton(_SHELL_TEXT.get(self.translator.locale,_SHELL_TEXT['en'])['hide']); self.context_toggle.clicked.connect(self.toggle_context)
        self._context_visible=True; panel=QWidget(); panel_layout=QVBoxLayout(panel); panel_layout.addWidget(self.context_toggle); panel_layout.addWidget(self.context); panel_layout.addStretch()
        splitter=QSplitter(); splitter.addWidget(self.nav); splitter.addWidget(self.pages); splitter.addWidget(panel); splitter.setStretchFactor(1,1)
        root=QWidget(); layout=QVBoxLayout(root); header=QHBoxLayout(); self.header_label=QLabel(); header.addWidget(self.header_label); self.ui_language_header=QComboBox(); [self.ui_language_header.addItem(x.name,x.code) for x in LANGUAGES.values()]; self.ui_language_header.setCurrentIndex(self.ui_language_header.findData(self.translator.locale)); header.addWidget(self.ui_language_header); self.pdf_checker_nav=QPushButton('PDF–DOCX-kontrol'); self.pdf_checker_nav.clicked.connect(lambda:self.open_module(PdfDocxQualityWindow)); header.addWidget(self.pdf_checker_nav); self.translation_lookup_nav=QPushButton('Oversættelsesordliste'); self.translation_lookup_nav.clicked.connect(lambda:self.open_module(TranslationLookupWindow)); header.addWidget(self.translation_lookup_nav); header.addStretch(); layout.addLayout(header); layout.addWidget(splitter); self.setCentralWidget(root); self._build_pages(); self.nav.setCurrentRow(0); self._refresh_shell_text()
        self.ui_language_header.currentIndexChanged.connect(self.switch_language)
    def _build_pages(self):
        dash=ModuleIntroduction('Dashboard',self.translator.locale,lambda:self.nav.setCurrentRow(11),parent=self); self.pages.addWidget(dash)
        settings_placeholder=QWidget(); self.pages.addWidget(settings_placeholder); self.ui_language=QComboBox(); [self.ui_language.addItem(language_name(x.code,self.translator.locale),x.code) for x in LANGUAGES.values()]; self.ui_language.setCurrentIndex(self.ui_language.findData(self.translator.locale)); self.ui_language.currentIndexChanged.connect(self.sync_language_from_settings); self.source_language=QComboBox(); self.target_language=QComboBox(); [c.addItem(language_name(x.code,self.translator.locale),x.code) for x in LANGUAGES.values() for c in (self.source_language,self.target_language)]; self.source_language.setCurrentText(language_name('en',self.translator.locale)); self.target_language.setCurrentText(language_name('da',self.translator.locale)); self.project_name=QLineEdit('Lokalt projekt'); self.project_dir=QLineEdit(str(Path.home())); save=QPushButton('Gem projekt'); save.clicked.connect(self.save_project)
        workflow_page=QWidget(); workflow_stack=QStackedWidget(workflow_page); self.workflow_stack=workflow_stack; self.workflow_intro=ModuleIntroduction('Project Workflow',self.translator.locale,lambda:self.focus_workflow(),parent=workflow_stack); workflow_stack.addWidget(self.workflow_intro); workflow_workspace=QWidget(); workspace_layout=QVBoxLayout(workflow_workspace); workflow_back=QPushButton('Tilbage til oversigt'); workflow_back.clicked.connect(lambda:self.show_workflow_overview()); workspace_layout.addWidget(QLabel('<h2>Projektworkflow – arbejdsområde</h2>')); workspace_layout.addWidget(workflow_back); workflow=ProjectWorkflow(); self.workflow=workflow; workflow_scroll=QScrollArea(); workflow_scroll.setWidgetResizable(True); workflow_scroll.setWidget(workflow); workspace_layout.addWidget(workflow_scroll); workflow_stack.addWidget(workflow_workspace); self.workflow_scroll=workflow_scroll; self.pages.addWidget(workflow_page)
        for name in ['Text Marker','Translation Risk Scanner','Language Interference Scanner','Word Index','File Inventory']:
            callback=(lambda: ComparisonWindow(self).exec()) if name == 'Word Index' else None
            page=ModuleIntroduction(name,self.translator.locale,lambda n=name:self.open_module(self.factories[n]),parent=self,comparison_callback=callback); self.pages.addWidget(page)
        page=ModuleIntroduction('Terminology',self.translator.locale,lambda:self.open_module(TerminologyWindow),parent=self); self.pages.addWidget(page)
        translation_page=ModuleIntroduction('Translation Lookup',self.translator.locale,lambda:self.open_module(TranslationLookupWindow),parent=self); self.pages.addWidget(translation_page)
        for name,factory in [('Glossaries & Rules',RulePackWindow),('Prompt Library',PromptLibraryWindow)]:
            callback=(lambda: ComparisonWindow(self).exec()) if name == 'Glossaries & Rules' else None
            page=ModuleIntroduction(name,self.translator.locale,lambda f=factory:self.open_module(f),parent=self,comparison_callback=callback); self.pages.addWidget(page)
        page=QWidget(); settings_stack=QStackedWidget(page); settings_stack.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding); self.settings_stack=settings_stack; self.settings_intro=ModuleIntroduction('Settings',self.translator.locale,lambda:self.focus_settings(),parent=settings_stack); settings_stack.addWidget(self.settings_intro); settings_workspace=QWidget(); settings_workspace.setMinimumWidth(760); settings_workspace.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding); settings_layout=QVBoxLayout(settings_workspace); settings_layout.setContentsMargins(32,24,32,32); settings_layout.setSpacing(14); settings_layout.addWidget(QLabel('<h2>Projektindstillinger</h2>')); settings_layout.addWidget(QLabel('Vælg sprog, projekt og arbejdsmapper. Felterne udvider sig med vinduet.')); settings_back=QPushButton('Tilbage til oversigt'); settings_back.setMaximumWidth(220); settings_back.clicked.connect(lambda:self.show_settings_overview()); settings_layout.addWidget(settings_back); self.settings_form=QFormLayout(); self.settings_form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow); [field.setMinimumWidth(360) for field in (self.ui_language,self.source_language,self.target_language,self.project_name,self.project_dir)]; self.settings_form.addRow('UI-sprog',self.ui_language); self.settings_form.addRow('Kildesprog',self.source_language); self.settings_form.addRow('Målsprog',self.target_language); self.settings_form.addRow('Projektnavn',self.project_name); self.settings_form.addRow('Projektmappe',self.project_dir); self.settings_form.addRow('',save); settings_layout.addLayout(self.settings_form); settings_layout.addStretch(1); settings_stack.addWidget(settings_workspace); self.pages.addWidget(page)
        page=ModuleIntroduction('Help',self.translator.locale,lambda:self.open_module(CsvExampleLibraryWindow),parent=self); checker=QPushButton('Åbn PDF-DOCX Quality Checker'); checker.clicked.connect(lambda:self.open_module(PdfDocxQualityWindow)); page.layout().addWidget(checker); self.pages.addWidget(page)
        page=QWidget(); page_layout=QVBoxLayout(page); page_layout.addWidget(QLabel('<h2>PDF- og dokumentkontrol</h2>')); page_layout.addWidget(QLabel('Undersøg først PDF-tekstgrundlaget med to uafhængige udtræksmetoder, eller sammenlign en original PDF med en konverteret DOCX. Fund er advarsler og kræver eventuelt manuel kontrol. Originalfiler ændres aldrig.')); open_checker=QPushButton('Åbn PDF- og dokumentkontrol'); open_checker.clicked.connect(lambda:self.open_module(PdfDocxQualityWindow)); diagnose=QPushButton('Åbn PDF-tekstdiagnose'); diagnose.clicked.connect(lambda:self.open_module(PdfSilentErrorWindow)); guide=QPushButton('Vejledning'); guide.clicked.connect(self.open_manual); page_layout.addWidget(open_checker); page_layout.addWidget(diagnose); page_layout.addWidget(guide); page_layout.addStretch(); self.pages.addWidget(page)
    def select_page(self,row):
        if row<0: return
        page_by_id={'dashboard':0,'workflow':2,'textmarker':3,'pdf_docx':14,'risk':4,'interference':5,'word_index':6,'inventory':7,'terminology':8,'translation_lookup':9,'rules':10,'prompts':11,'settings':12,'help':13}; module_id=_NAV_PAGE_IDS[row]; index=page_by_id[module_id]; self.pages.setCurrentIndex(index); name=self.nav.item(row).text(); page=self.pages.widget(index); intro=page if isinstance(page,ModuleIntroduction) else page.findChild(ModuleIntroduction); labels=_SHELL_TEXT.get(self.translator.locale,_SHELL_TEXT['en']); self.context.setText(f'{name}\n\n{intro._purpose.text()}\n\n{labels["context"]}\n{intro._input.text()}\n{intro._output.text()}') if intro else self.context.setText(f'{name}\n\n{labels["context"]}')
    def toggle_context(self): self._context_visible=not self._context_visible; self.context.setVisible(self._context_visible); labels=_SHELL_TEXT.get(self.translator.locale,_SHELL_TEXT['en']); self.context_toggle.setText(labels['hide'] if self._context_visible else labels['show'])
    def switch_language(self):
        code=self.ui_language_header.currentData(); self.translator.set_locale(code); set_current_locale(code); self.ui_language.blockSignals(True); self.ui_language.setCurrentIndex(self.ui_language.findData(code)); self.ui_language.blockSignals(False); QSettings('Nenolink','TextTools').setValue('ui_locale',code); self._refresh_shell_text(); self.context.setText(self.translator.text('shell.language_changed'))
    def _refresh_shell_text(self):
        labels=_SHELL_TEXT.get(self.translator.locale,_SHELL_TEXT['en']); self.header_label.setText(labels['ui']); self.context_toggle.setText(labels['hide'] if self._context_visible else labels['show']); current=self.nav.currentRow(); self.nav.blockSignals(True); self.nav.clear(); self.nav.addItems(_nav_labels(self.translator.locale)); self.nav.setCurrentRow(current); self.nav.blockSignals(False)
        for combo in (self.ui_language,self.ui_language_header):
            selected=combo.currentData(); combo.blockSignals(True); combo.clear(); [combo.addItem(language_name(x.code,self.translator.locale),x.code) for x in LANGUAGES.values()]; combo.setCurrentIndex(combo.findData(selected)); combo.blockSignals(False)
        for combo in (self.source_language,self.target_language):
            selected=combo.currentData(); combo.blockSignals(True); combo.clear(); [combo.addItem(language_name(x.code,self.translator.locale),x.code) for x in LANGUAGES.values()]; combo.setCurrentIndex(combo.findData(selected)); combo.blockSignals(False)
        self.context.setVisible(self._context_visible); self.select_page(current)
        for introduction in self.findChildren(ModuleIntroduction):
            introduction.refresh(self.translator.locale)
    def sync_language_from_settings(self):
        self.ui_language_header.setCurrentIndex(self.ui_language_header.findData(self.ui_language.currentData()))
    def focus_settings(self):
        self.settings_stack.setCurrentIndex(1)
        self.project_name.setFocus()
        self.context.setText('Projektindstillinger\n\nArbejdsområde\nUI-sprog, kilde- og målsprog, projektnavn og projektmappe gemmes lokalt.')
    def show_settings_overview(self):
        self.settings_stack.setCurrentIndex(0)
        self.context.setText('Indstillinger\n\nOversigt\nVælg Åbn modul for at redigere projektindstillinger.')
    def focus_workflow(self):
        self.workflow_stack.setCurrentIndex(1)
        self.workflow.setFocus()
        self.context.setText('Projektworkflow\n\nArbejdsområde\nOpret projekt, importér rule packs, vælg input-DOCX og start scanning.')
    def show_workflow_overview(self):
        self.workflow_stack.setCurrentIndex(0)
        self.context.setText('Projektworkflow\n\nOversigt\nVælg Åbn modul for at starte arbejdsområdet.')
    def save_project(self):
        path=Path(self.project_dir.text())/'nenolink-project.json'; profile=ProjectProfile('default',self.project_name.text(),self.source_language.currentData(),self.target_language.currentData(),{'default':self.project_dir.text(),'source':self.project_dir.text(),'target':self.project_dir.text()},[],[],{}); ProjectStore(path).save(profile); self.context.setText(f'Projekt gemt: {path}')
    def open_module(self,factory):
        key=factory.__name__; module=self.modules.get(key)
        if module is None:
            module=factory(); self.modules[key]=module
        module.show(); module.raise_(); module.activateWindow()
    def open_manual(self):
        root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[3])); code=self.translator.locale.upper(); candidates=[root/'docs'/'manual'/f'USER_MANUAL_{code}.pdf',root/'docs'/'manual'/f'USER_MANUAL_{code}.md',root/'docs'/'manual'/'USER_MANUAL_EN.md']
        path=next((p for p in candidates if p.exists()),None)
        if path: QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
        else: self.context.setText('Manual PDF mangler. Kør dokumentations-buildet først.')
    def start_tutorial(self): FirstRunTutorial(self).exec()

Launcher=AppShell

def main():
    app=QApplication([]); window=AppShell(); window.show(); app.exec()
