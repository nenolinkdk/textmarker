# Nenolink Text Tools v0.4.1 — Brugervejledning

## Start og privatliv

Start Windows TEST-programmet eller Python-entrypointet. Behandlingen foregår lokalt; dokumenter og rapporter uploades ikke.

## Hovedworkflow

Åbn **Project Workflow**, opret et projekt, vælg kilde- og målsprog, vælg projektmappe, importér kompatible canonical rule-pack CSV-filer, markér packs og aktivér dem, vælg derefter et DOCX og start scanning. Resultater gemmes i projektets `outputs`-mappe og registreres i File Inventory.

Programmet afviser inkompatible sprogpar, manglende packs, konflikter mellem rule IDs og eksisterende outputfiler. Annullering publicerer ikke ufuldstændige outputs.

## Moduler

Text Marker markerer udtryk i et separat DOCX. Translation Risk Scanner og Language Interference Scanner laver regelbaserede fund. Word Index tæller ord med valgfri dansk/norsk stopordsfiltrering. File Inventory gemmer lokale filreferencer. Glossaries & Rules håndterer lokale rule packs. Prompt Library gemmer lokale skabeloner uden AI-tjeneste.

## Farver og rapporter

Rød, orange og gul angiver review-prioritet, ikke bekræftede oversættelsesfejl. Brug occurrence- og summary-CSV sammen med det markerede DOCX.

## Fejlfinding og begrænsninger

Brug unikke outputnavne, kontrollér at rule packs passer til projektets sprogpar, og vær opmærksom på warnings for ikke-understøttede DOCX-strukturer. TBX, TMX og XLIFF er ikke implementeret. Microsoft Word-verifikation er stadig manuel.
Text Marker-farver: TXT kan bruge `udtryk%farve`, og CSV bruger kolonnen `color`. Uden farve bruges `yellow`. Brug `%%` for et bogstaveligt procenttegn. Farverne kommer fra programmets Word-palette og kontrolleres ved indlæsning.
## Terminologi

Åbn Terminologi, klik **Indlæs eksempeltermer**, kontrollér fem eksempelposter, vælg et begreb, redigér eller tilføj egne termer, importér eventuelt egen CSV, og eksportér. Indlæs eksempeltermer bruger den bundtede CSV direkte; Importér CSV er til en ekstern fil med preview og mapping. De ti canonical kolonner er `concept_id`, `term_id`, `language`, `term`, `definition`, `subject_field`, `source_reference`, `approval_status`, `client_id` og `project_id`.
## Ordlister og regler

En regel er et kontrollerbart udtryk; en regelpakke samler regler til et sprogpar eller formål. Klik **Indlæs eksempelregler** for fem demonstrationsregler uden filvælger, eller brug **Importér CSV** til egne filer. Vælg regler for detaljer, aktivér/deaktivér dem, og tilknyt valgte regelpakker til en projektprofil. Tilknytning starter ikke scanning. Translation Risk-, Language Interference-, canonical rule-pack- og glossary-formater er forskellige.
Et begreb samler betydningen; en term er en konkret betegnelse; en oversættelse er termen på et andet sprog; et synonym er en alternativ term på samme sprog. Eksempel: begrebet “hilsen” har `Hello` på engelsk og `Hej` på dansk.
## PDF–DOCX-kontrol

Vælg PDF–DOCX-kontrol i hovednavigationen. Vælg original PDF og konverteret DOCX, eller klik **Indlæs eksempelpar**. Gennemgå fundene, og klik **Opret markeret DOCX** for en separat kontrolkopi. Kontrolmærkerne er korte og farvede: magenta manglende tekst, blå ændret tekst, orange ekstra tekst og lilla gentaget tekst. Vælg Word-kommentarer: **Alle fund**, **Kun væsentlige fund** eller **Ingen**; kun sikre ankre kommenteres, mens usikre fund kræver manuel kontrol. Eksportér CSV eller HTML. Original PDF og DOCX ændres aldrig.
# PDF-tekstdiagnose (I.8B24B)

Vælg en PDF og start diagnosen. Programmet sammenligner PyMuPDF og pypdf, viser sidefund og kan eksportere CSV/HTML. Fund er advarsler og er ikke nødvendigvis fejl. Brug manuel kontrol eller OCR ved behov. Funktionen kan også åbnes før PDF–DOCX-sammenligning; alvorlige parserfejl skal vurderes først.

## Følsomme ord og udtryk

I Tekstmarkering kan du klikke **Markér følsomme ord og udtryk**. Programmet bruger en dansk ordliste, markerer mulige fund med gul baggrund og gemmer en separat DOCX. Fund er sproglige advarsler og skal vurderes i kontekst; teksten ændres ikke automatisk.
# Oversættelsesordliste

Åbn modulet i venstremenuen mellem Terminologi og Ordlister og regler. Indlæs en lokal Excel-ordliste og et dokument. Direkte fund vises først; relaterede udtryk kan slås til eller fra. Klik eller hold musen over et fund for at se oversættelser. En Word-kopi kan oprettes med kommentarer, mens originalen bevares.
