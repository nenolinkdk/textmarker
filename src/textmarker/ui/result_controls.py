import os, sys, html, tempfile
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget, QMessageBox
from textmarker.ui.ui_texts import ui, current_locale

_ANCHOR_MODULES = {
    'dashboard.overview':'Dashboard', 'projects.create':'Project Workflow', 'textmarker.overview':'Text Marker',
    'scanner.overview':'Translation Risk Scanner', 'interference.overview':'Language Interference Scanner',
    'wordindex.overview':'Word Index', 'inventory.overview':'File Inventory', 'terminology.overview':'Terminology',
    'rules.overview':'Glossaries & Rules', 'prompts.overview':'Prompt Library', 'settings.overview':'Settings', 'help.overview':'Help',
}

def combined_guide_path(anchor, locale=None):
    from textmarker.ui.step_guide import _steps, _troubleshooting
    locale = locale or current_locale()
    titles = {'da':'Samlet vejledning','sv':'Samlad guide','nb':'Samlet veiledning','en':'Combined guide','de':'Gesamtanleitung','fr':'Guide complet'}
    labels = {'da':('Eksempel','Forventet resultat','Fejlfinding'),'sv':('Exempel','Förväntat resultat','Felsökning'),'nb':('Eksempel','Forventet resultat','Feilsøking'),'en':('Example','Expected result','Troubleshooting'),'de':('Beispiel','Erwartetes Ergebnis','Fehlerbehebung'),'fr':('Exemple','Résultat attendu','Dépannage')}[locale if locale in titles else 'en']
    body = [f'<!doctype html><meta charset="utf-8"><title>{html.escape(titles.get(locale, titles["en"]))}</title><style>body{{font:16px system-ui;line-height:1.55;max-width:900px;margin:2rem auto;padding:0 1rem}}nav{{background:#eef3f7;padding:1rem;position:sticky;top:0}}nav a{{margin-right:1rem}}article{{margin-bottom:2rem}}code{{background:#eee;padding:.1rem .25rem;overflow-wrap:anywhere}}.table-wrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;table-layout:fixed}}th,td{{border:1px solid #cbd5e1;padding:.45rem;vertical-align:top;overflow-wrap:anywhere}}th{{background:#dbeafe;text-align:left}}tbody tr:nth-child(even){{background:#f8fafc}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f5f9;padding:1rem}}</style><h1>{html.escape(titles.get(locale, titles["en"]))}</h1><nav>']
    for module_anchor, module in _ANCHOR_MODULES.items():
        body.append(f'<a href="#{module_anchor}">{html.escape(module)}</a> ')
    body.append('</nav>')
    for module_anchor, module in _ANCHOR_MODULES.items():
        body.append(f'<section id="{module_anchor}"><h2>{html.escape(module)}</h2>')
        if module == 'Terminology':
            from textmarker.terminology.csv_io import CANONICAL_FIELD_INFO, CANONICAL_FIELDS
            terminology_intro = {
                'da': 'Et begreb er en fælles betydning med ét concept_id. En term er en sproglig betegnelse; en oversættelse er en term på et andet sprog, og et synonym er en alternativ term på samme sprog. Eksempel: Hello og Hej er termer under samme begreb. Klik Indlæs eksempeltermer for at indlæse fem poster direkte og idempotent. Brug + Nyt begreb til et nyt begreb og + Tilføj term til en oversættelse eller et synonym. Definition og fagområde forklarer brugen, status viser om termen er preferred, admitted, deprecated eller forbidden, og project_id knytter termen til et projekt. En termbase gør godkendte termer søgbare og hjælper med konsekvent sprogbrug.',
                'en': 'A concept is a shared meaning identified by one concept_id. A term is a linguistic label; a translation is a term in another language, and a synonym is an alternative term in the same language. Example: Hello and Hej are terms under one concept. Click Load example terms to insert five records directly and idempotently. Use + New concept for a new concept and + Add term for a translation or synonym. Definition and subject field explain usage, status indicates preferred, admitted, deprecated or forbidden, and project_id links a term to a project. A termbase makes approved terms searchable and supports consistent language.',
                'fr': 'Un concept est un sens partagé identifié par un concept_id. Un terme est une désignation linguistique ; une traduction est un terme dans une autre langue et un synonyme est une autre désignation dans la même langue. Exemple : Hello et Hej sont des termes d’un même concept. Cliquez sur Charger les termes d’exemple pour importer directement cinq entrées, sans doublons. Utilisez + Nouveau concept pour créer un concept et + Ajouter un terme pour une traduction ou un synonyme. La définition et le domaine précisent l’usage ; le statut indique preferred, admitted, deprecated ou forbidden ; project_id relie le terme à un projet. Une base terminologique rend les termes validés consultables et favorise la cohérence.',
                'sv': 'Ett koncept är en gemensam betydelse med ett concept_id. En term är en språklig beteckning; en översättning är en term på ett annat språk och en synonym är en alternativ term på samma språk. Exempel: Hello och Hej är termer under samma koncept. Klicka på Läs in exempeltermer för att läsa in fem poster direkt utan dubbletter. Använd + Nytt koncept för ett nytt koncept och + Lägg till term för en översättning eller synonym. Definition och ämnesfält beskriver användningen, status visar preferred, admitted, deprecated eller forbidden och project_id kopplar termen till ett projekt. En termbas gör godkända termer sökbara och stöder konsekvent språkbruk.',
                'nb': 'Et konsept er en felles betydning med ett concept_id. En term er en språklig betegnelse; en oversettelse er en term på et annet språk, og et synonym er en alternativ term på samme språk. Eksempel: Hello og Hej er termer under samme konsept. Klikk Last inn eksempeltermer for å legge inn fem poster direkte uten duplikater. Bruk + Nytt konsept for et nytt konsept og + Legg til term for en oversettelse eller et synonym. Definisjon og fagområde forklarer bruken, status viser preferred, admitted, deprecated eller forbidden, og project_id knytter termen til et prosjekt. En termbase gjør godkjente termer søkbare og støtter konsekvent språkbruk.',
                'de': 'Ein Konzept ist eine gemeinsame Bedeutung mit einer concept_id. Ein Terminus ist eine sprachliche Bezeichnung; eine Übersetzung ist ein Terminus in einer anderen Sprache, ein Synonym eine alternative Bezeichnung in derselben Sprache. Beispiel: Hello und Hej sind Terme desselben Konzepts. Klicken Sie auf Beispielterme laden, um fünf Einträge direkt und ohne Duplikate zu laden. Verwenden Sie + Neues Konzept für ein neues Konzept und + Begriff hinzufügen für eine Übersetzung oder ein Synonym. Definition und Fachgebiet erklären die Verwendung, der Status bezeichnet preferred, admitted, deprecated oder forbidden, und project_id verknüpft den Term mit einem Projekt. Eine Terminologiedatenbank macht geprüfte Terme auffindbar und unterstützt konsistente Sprache.'
            }
            body.append('<p>' + html.escape(terminology_intro.get(locale, terminology_intro['en'])) + '</p>')
            set_help = {
                'da':'Terminologisæt er en midlertidig projektvisning: vælg op til fem CSV-kilder, vælg Foreningsmængde eller Fællesmængde, klik Sammenlign glossarer, gennemgå mulige konflikter og eksportér en separat rapport. Indlæs eksempelsæt ændrer ikke databasen eller kildefilerne.',
                'en':'Terminology set is a temporary project view: choose up to five CSV sources, select Union or Intersection, click Compare glossaries, review possible conflicts and export a separate report. Load example set changes neither the database nor source files.',
                'fr':'Jeu terminologique est une vue temporaire du projet : choisissez jusqu’à cinq sources CSV, sélectionnez Union ou Intersection, cliquez sur Comparer les glossaires, examinez les conflits possibles et exportez un rapport séparé. Charger le jeu d’exemple ne modifie ni la base ni les fichiers sources.',
                'sv':'Terminologiset är en tillfällig projektvy: välj upp till fem CSV-källor, välj union eller snitt, klicka på Jämför ordlistor, granska möjliga konflikter och exportera en separat rapport. Exempelsetet ändrar varken databasen eller källfilerna.',
                'nb':'Terminologisett er en midlertidig prosjektvisning: velg opptil fem CSV-kilder, velg union eller snitt, klikk Sammenlign ordlister, vurder mulige konflikter og eksporter en separat rapport. Eksempelssettet endrer verken databasen eller kildefilene.',
                'de':'Der Terminologiesatz ist eine temporäre Projektansicht: Wählen Sie bis zu fünf CSV-Quellen, wählen Sie Vereinigung oder Schnittmenge, klicken Sie auf Glossare vergleichen, prüfen Sie mögliche Konflikte und exportieren Sie einen separaten Bericht. Das Laden des Beispielsatzes ändert weder Datenbank noch Quelldateien.'
            }
            body.append('<p>' + html.escape(set_help.get(locale, set_help['en'])) + '</p>')
            rows=''.join('<tr>' + ''.join(f'<td>{html.escape(str(cell))}</td>' for cell in info) + '</tr>' for info in CANONICAL_FIELD_INFO)
            body.append('<h3 id="terminology.csv-format">CSV-filformat</h3><p>Fast header: <code>' + html.escape(','.join(CANONICAL_FIELDS)) + '</code></p><div class="table-wrap"><table><thead><tr><th>Kolonne</th><th>Betydning</th><th>Krav</th><th>Type/tilladte værdier</th><th>Eksempel</th><th>Ved fejl</th></tr></thead><tbody>' + rows + '</tbody></table></div>')
        for index, (title, instruction, example, expected) in enumerate(_steps(module, locale)):
            troubleshooting = _troubleshooting(module, index, locale)
            body.append(f'<article id="{module_anchor}.step-{index+1}"><h3>{index+1}. {html.escape(title)}</h3><p><strong>{html.escape(instruction)}</strong></p><p><b>{labels[0]}:</b> {html.escape(example)}</p><p><b>{labels[1]}:</b> {html.escape(expected)}</p><p><b>{labels[2]}:</b> {html.escape(troubleshooting)}</p></article>')
        body.append('</section>')
    root = Path(tempfile.gettempdir()) / 'Nenolink' / 'TextTools' / 'guides'
    root.mkdir(parents=True, exist_ok=True)
    target = root / f'nenolink_text_tools_manual_{locale}.html'
    target.write_text('\n'.join(body), encoding='utf-8')
    return target

def resource_file(relative):
    root = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[3]))
    return root / relative

def open_help_anchor(anchor, parent=None, locale=None):
    path=combined_guide_path(anchor, locale)
    if not path.is_file():
        if parent: QMessageBox.warning(parent,'Hjælp mangler',f'Offline-manualen blev ikke fundet: {path}')
        return False
    url=QUrl.fromLocalFile(str(path)); url.setFragment(anchor)
    return QDesktopServices.openUrl(url)

class ResultRow(QWidget):
    """Compact result controls; path is always set from the committed output."""
    def __init__(self, parent=None):
        super().__init__(parent); self.path=None; self.name=QLabel('Intet resultat endnu'); self.name.setToolTip(''); self.open=QPushButton('Åbn resultat' if ui('open')=='Åbn' else ui('open')+' result'); self.folder=QPushButton('Åbn mappe' if ui('open')=='Åbn' else ui('open')+' folder'); self.open.setEnabled(False); self.folder.setEnabled(False)
        row=QHBoxLayout(self); row.setContentsMargins(0,0,0,0); row.addWidget(self.name,1); row.addWidget(self.open); row.addWidget(self.folder); self.open.clicked.connect(self.open_result); self.folder.clicked.connect(self.open_folder)
    def set_result(self, path):
        self.path=Path(path) if path else None; valid=bool(self.path and self.path.is_file()); self.open.setEnabled(valid); self.folder.setEnabled(valid); self.name.setText(self.path.name if self.path else 'Intet resultat endnu'); self.name.setToolTip(str(self.path) if self.path else '')
    def clear(self): self.set_result(None)
    def open_result(self):
        if self.path and self.path.is_file(): QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.path)))
    def open_folder(self):
        if self.path and self.path.is_file(): QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.path.parent)))

class HelpLinks(QWidget):
    def __init__(self, anchors, parent=None):
        super().__init__(parent); row=QHBoxLayout(self); row.setContentsMargins(0,0,0,0)
        anchor = anchors[0][1] if anchors else 'help.overview'
        button=QPushButton(ui('guide')); button.setProperty('help_id', anchor); button.clicked.connect(lambda _,a=anchor:self.open_anchor(a)); row.addWidget(button)
    def open_anchor(self, anchor):
        open_help_anchor(anchor,self)
