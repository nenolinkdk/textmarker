# Nenolink Text Tools v0.5 – Benutzerhandbuch

Diese Offline-Anleitung beschreibt die lokale Übersetzungsprüfung. Die Oberflächensprache sowie Quell- und Zielsprache werden unabhängig gespeichert.

## Dateien und Regeln

Text Marker verarbeitet DOCX/TXT mit einer CSV-, MD- oder TXT-Ausdrucksliste. Der Translation Risk Scanner verlangt `expression,category,color,severity,explanation,suggestion,enabled` und erzeugt eine markierte DOCX sowie occurrence- und optionale summary-CSV. Der Language Interference Scanner verlangt `rule_id,expression,language,category,severity,color,explanation,suggestion,enabled`. Canonical Rule Packs besitzen elf eigene Spalten; Formate dürfen nicht vermischt werden. UTF-8 und der erkannte CSV-Trenner werden verwendet. Ausgaben werden separat veröffentlicht, die Quelle bleibt unverändert.

## Module und Interpretation

Dashboard und Project Workflow verbinden Projekt, Sprachpaar, Arbeitsordner, Rule Packs und Dokument. Translation Risk Scanner markiert mögliche falsche Freunde und irreführende Ähnlichkeiten verwandter Sprachen; ein Treffer ist kein bestätigter Fehler. Language Interference Scanner liefert RED/ORANGE/YELLOW-Kandidaten, wobei gemeinsame skandinavische Wörter durchaus korrekt sein können. Word Index zählt Wörter aus DOCX/TXT mit optionalen dänischen oder norwegischen Stoppwörtern und exportiert CSV/TXT für Terminologie- und Interferenzprüfung.

File Inventory speichert lokale Pfade und kennzeichnet fehlende Dateien. Terminology verwaltet Konzepte, mehrsprachige Terme, Status und CSV-Mappings in SQLite; Dubletten werden nur angezeigt. Glossaries & Rules importiert, validiert, bearbeitet und exportiert Rule Packs. Prompt Library und Prompt Builder erzeugen lokale, editierbare Review-Prompts ohne Cloud-Dienst. Settings speichert Sprache, Projekt und Ordner; Help öffnet passende Offline-Anker.

## Tutorials

1. Norsk→Dänisch: Risk Scanner öffnen, norwegische DOCX und `data/examples/risk_rules_no_da.csv` wählen, Ausgabe angeben, scannen und jeden Treffer im Kontext der dänischen Übersetzung prüfen.
2. Interferenz: neun-spaltige Regeldatei wählen, Kategorien filtern, scan ausführen und Erklärung/Suggestion lesen; Kandidat und Fehler nicht verwechseln.
3. Word Index: Sprache `nb` oder `da`, Stoppwörter an/aus, CSV/TXT exportieren und häufige Wörter als Terminologie-Kandidaten prüfen.
4. Terminology: Konzept und Terme in zwei Sprachen anlegen, Status setzen, Kunden-CSV mappen, Dubletten prüfen und canonical CSV exportieren.
5. Text Marker: separates DOCX und Ausdrucksliste wählen, starten und das neue DOCX öffnen; niemals über die Quelle speichern.
6. Regeldatei: Beispiel kopieren, exakte Header behalten, UTF-8 speichern und Validierungsfehler vor dem Scan beheben.
7. Prompt Library/Builder: Template, `nb`→`da`, Genre und Kriterien wählen, Preview bearbeiten, persönliche Kopie speichern und TXT exportieren.

## Grenzen

Ungültige oder gemischte CSV-Schemata werden abgelehnt. Automatische Treffer müssen linguistisch geprüft werden. Die Word-Reparatur- und Formatprüfung ist ein manueller Akzeptanzschritt.
Text-Marker-Farben: TXT kann `Ausdruck%Farbe` verwenden, CSV die Spalte `color`. Ohne Farbe wird `yellow` verwendet. Für ein wörtliches Prozentzeichen verwenden Sie `%%`.
## Terminologie

Öffnen Sie Terminologie, klicken Sie auf **Beispielbegriffe laden**, prüfen Sie fünf Einträge, wählen Sie ein Konzept, bearbeiten oder ergänzen Sie Begriffe, importieren Sie bei Bedarf eine eigene CSV und exportieren Sie. Beispielbegriffe laden verwendet die gebündelte CSV direkt; CSV importieren gilt für eine externe Datei mit Vorschau und Zuordnung. Die zehn canonical-Spalten sind `concept_id`, `term_id`, `language`, `term`, `definition`, `subject_field`, `source_reference`, `approval_status`, `client_id` und `project_id`.
## Glossare und Regeln

Eine Regel ist ein prüfbarer Ausdruck; ein Regelpaket bündelt Regeln für ein Sprachpaar oder einen Zweck. Klicken Sie auf **Beispielregeln laden**, um fünf Demonstrationsregeln ohne Dateidialog zu laden, oder verwenden Sie **CSV importieren** für eigene Dateien. Wählen Sie Regeln für Details, aktivieren/deaktivieren Sie sie und ordnen Sie ausgewählte Pakete einem Projektprofil zu. Die Zuordnung startet keinen Scan. Die Formate für Translation Risk, Language Interference, canonical rule-pack und Glossare sind verschieden.
Ein Konzept enthält die gemeinsame Bedeutung; ein Begriff ist eine konkrete Bezeichnung; eine Übersetzung ist die Bezeichnung in einer anderen Sprache; ein Synonym ist eine alternative Bezeichnung in derselben Sprache. Beispiel: Das Konzept „Gruß“ hat `Hello` auf Englisch und `Hej` auf Dänisch.
## PDF–DOCX-Prüfung

Wählen Sie PDF–DOCX-Prüfung in der Hauptnavigation. Wählen Sie die originale PDF und die konvertierte DOCX oder klicken Sie **Beispielpaar laden**. Prüfen Sie die Befunde und erstellen Sie bei Bedarf mit **Markierte DOCX erstellen** eine separate Kontrollkopie. Die Marken sind kurz und farbig: Magenta für fehlenden, Blau für geänderten, Orange für zusätzlichen und Violett für wiederholten Text. Wählen Sie Word-Kommentare: **Alle Befunde**, **Nur wichtige Befunde** oder **Keine**. Kommentare werden nur an sicheren Ankern erstellt; unsichere Befunde erfordern eine manuelle Prüfung. Exportieren Sie CSV oder HTML. Originaldateien werden nie verändert.
# PDF-Textdiagnose (I.8B24B)

Wählen Sie eine PDF-Datei und starten Sie die Diagnose. Das Programm vergleicht PyMuPDF und pypdf, zeigt Ergebnisse pro Seite und exportiert CSV/HTML. Ergebnisse sind Warnungen und nicht unbedingt Fehler. Verwenden Sie bei Bedarf eine manuelle Prüfung oder OCR.

## Sensible Wörter und Ausdrücke

Klicken Sie in Textmarkierung auf **Sensible Wörter und Ausdrücke markieren**. Die dänische Liste markiert mögliche Treffer gelb und speichert eine separate DOCX-Datei. Treffer sind sprachliche Warnungen und müssen im Kontext geprüft werden; der Text wird nie automatisch geändert.
# Übersetzungswörterbuch

Öffnen Sie das Modul zwischen Terminologie und Glossare und Regeln. Laden Sie eine lokale Excel-Liste und ein Dokument. Direkte Treffer erscheinen zuerst; verwandte Ausdrücke können deaktiviert werden. Klicken oder überfahren Sie einen Treffer, um Übersetzungen zu sehen. Eine separate Word-Kopie kann Kommentare erhalten, ohne die Originaldatei zu ändern.
