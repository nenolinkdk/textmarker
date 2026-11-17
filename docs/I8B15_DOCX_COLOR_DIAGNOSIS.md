# I.8B15 – DOCX-farvediagnose

GUI-kaldestakken er: `PdfDocxQualityWindow.mark_docx` → `create_marked_docx_with_status` → den isolerede `color_engine` via `_highlight` → `add_missing_comments` → genåbning af den gemte DOCX. `open_docx` åbner `self.marked_path`, altså den netop valgte outputfil.

Den aktive farvemotor er `textmarker.pdf_docx_checker.color_engine` med `w:highlight`. Kommentarerne ligger i `comments.py` og ændrer ikke farvemotorens run-formatering. Hvert output får en sidecar `.diagnosis.json` med absolutte stier, tidspunkt, SHA-256, fundantal, highlight-segmenter, kommentarantal og faktisk XML-highlight.

Eksempelparrets overlap prioriteres således: `MISSING_TEXT` (40), `CHANGED_TEXT` (30), `EXTRA_TEXT` (20), `REPEATED_TEXT` (10). Derfor får et overlappende fund status `MANUAL_REVIEW` og rapporteres ikke som farvemarkeret. Kommentarstatus og farvemarkeringsstatus holdes adskilt.

Automatisk XML-verifikation dokumenterer den faktiske gemte fil, men er ikke visuel Word-godkendelse. Manuel test med kommentarpanelet lukket er fortsat nødvendig.
