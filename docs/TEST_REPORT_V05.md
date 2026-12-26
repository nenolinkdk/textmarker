# Nenolink Text Tools v0.5 — test report

## A. Testgrundlag

- Programversion: Nenolink Text Tools v0.5
- Branch: `feature/text-tools-v0.5`
- Commit: `6aa355add810e54d93169bba69266895f143f0bc` plus documentation changes in the current working phase
- Testdato: 2026-11-16
- Testmiljø: Windows 11 x64, `QT_QPA_PLATFORM=offscreen` for automated Qt tests
- Python: 3.12.14 in `.clean-build-venv` for packaging; project test interpreter `.venv`
- PySide6: 6.7.3 in the clean build environment
- PyInstaller: 6.11.1

## B. Testoversigt

- Automatiserede tests: **156 bestået, 0 fejlet, 0 oversprunget**.
- Kendt advarsel: én `PytestCacheWarning` på grund af manglende adgang til `.pytest_cache`; den påvirker ikke testresultaterne.
- Windows smoke-test: bestået med exit code 0; output var `QtCore OK; QtWidgets OK; main window OK`.
- Manuel GUI-brugeraccept: I.7.9B blev manuelt gennemgået tidligere; I.7.9C har automatiseret navigation og klik på eksempelpar, men en ny fuld seks-sprogs click-through er ikke dokumenteret her.

## C. Funktionelle tests

De 13 moduler er dækket af eksisterende modul-, launcher-, guide- og integrationstests. De vigtigste områder er:

1. Dashboard og Help: navigation, modulruter og samlet manual.
2. Project Workflow: projektprofil, sprogpar, rule packs, scanning og outputreferencer.
3. Text Marker: DOCX/TXT/CSV-termlister, matching, farver og separat output.
4. Translation Risk Scanner: CSV-validering, risikofund, DOCX-markering og rapporter.
5. Language Interference Scanner: ni-kolonne-regler, kategorier, validering og rapporter.
6. Word Index: frekvensberegning, stopord og CSV/TXT-output.
7. File Inventory: lokale filreferencer, genbrug og manglende filer.
8. Terminology: SQLite CRUD, canonical import/export, statusser, eksempeldata, idempotens og databevarelse.
9. Glossaries & Rules: regelpakke-schemaer, import, aktivering og eksport.
10. Prompt Library: lokale skabeloner, redigering, lagring og eksport.
11. Settings: sprog- og projektpræferencer.
12. Terminology sets/File comparison: union/intersection, CSV-sammenligning, statustabel, filtre, tvetydigheder og CSV/HTML-rapporter.

## D. Regressionstests

Regressionerne kontrollerer blandt andet eksisterende import/eksport, canonical schema, databasepersistens, seks-sprogs guides, Terminology-dialoger, Terminologisæt, Filsammenligning, eksempelpar, filteradfærd og at nye sammenligninger ikke ændrer tidligere resultater.

## E. Sikkerhed og dataintegritet

- Originale CSV-filer åbnes kun til læsning og overskrives ikke.
- Terminologisæt og Filsammenligning skriver ikke til SQLite.
- Eksport af eksisterende data afvises, hvis destinationen allerede findes.
- Ugyldig encoding, schema, filtype, manglende felter og dubletter håndteres som strukturerede fejl/advarsler.
- HTML-rapporter HTML-escaper alle kildeværdier.
- GUI-filtre ændrer ikke eksportgrundlaget.
- Fejl invaliderer resultater og deaktiverer eksport, indtil en ny sammenligning er gennemført.

## F. Kendte begrænsninger

- Den seneste automatiske Windows-test er en proces- og Qt-smoke-test, ikke en fuld manuel seks-sprogs brugeraccepttest.
- Word-visualisering og Microsoft Word-baseret slutkontrol er ikke en del af offscreen-testsuiten.
- Cache-advarslen kræver kun en skrivebar pytest-cachemappe for at forsvinde.

## G. Godkendelse

| Fase | Implementeret | Automatiseret testet | Manuelt testet | Status |
|---|---|---|---|---|
| I.7.7 Terminology | Ja | Ja | Ja, tidligere rapporteret | Godkendt tidligere |
| I.7.8 Terminologisæt | Ja | Ja | Ja, tidligere rapporteret | Godkendt tidligere |
| I.7.9A sammenligningsmotor | Ja | Ja | Ikke relevant som GUI-fase | Automatiseret godkendt |
| I.7.9B GUI/rapporter | Ja | Ja | Delvist tidligere rapporteret; ny fuld click-through afventer | Afventer endelig manuel godkendelse |
| I.7.9C navigation/eksempelpar | Ja | Ja | Ikke fuldt manuelt gennemgået | Afventer manuel godkendelse |
| I.7.9D layout/læsbare værdier | Ja | Ja | Ikke fuldt manuelt gennemgået i begge temaer | Afventer manuel godkendelse |

Historiske resultater er markeret som tidligere rapporterede og er ikke genfremsat som nye manuelle tests.
## I.8A PDF–DOCX Quality Checker (2026-11-16)

## I.8B24A PDF Silent Error Detection

The new package is isolated from the existing PDF–DOCX checker. Static compilation and model-level verification are pending a test environment with `pypdf` installed; no full I.8B24A acceptance claim is made yet. The required synthetic fixture matrix and 10/100/300/500-page performance measurements remain open. PyMuPDF's AGPL/commercial-license clearance is also open for the closed Windows product.

## I.8B24A.1 verification gate

- Regression suite: **170 passed, 0 failed**, with one existing PyMuPDF/fitz deprecation warning.
- Real fixtures: **15/15** completed with status `complete`.
- Simulated fixtures: **5**, explicitly separated in the manifest.
- Benchmarks: 10, 100, 300 and 500 pages completed; results are in `docs/I8B24A1_BENCHMARK.md` and the generated JSON.
- Acceptance status: **Technical PASS**. Commercial distribution remains **BLOCKED** by `DISTRIBUTION_LICENSE_PENDING`; this is a separate gate.
- CER/WER: PyMuPDF and pypdf both measured 0.0 normalized CER/WER and 0.014035 raw CER / 0.0 raw WER on the deterministic PDF01 reference.
- Failure fixtures: truncated, invalid-content and wrong-password PDFs returned controlled `failed`/`PARSER_ERROR`; valid encrypted PDF behavior is recorded as parser-dependent and never assumed successful.
- Full suite after I.8B24A.2: **175 passed, 0 failed**, one upstream fitz deprecation warning.

## I.8B24B GUI integration

- Full automated suite: **177 passed, 0 failed**, one existing fitz deprecation warning.
- New GUI checks cover offscreen construction, input state, report export, parser diagnostics and preservation of the PDF–DOCX regression suite.
- Frozen build smoke-test: passed; process remained alive after five seconds.
- TEST.exe: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 72,239,814 bytes, SHA-256 `4FA929F5A3E976555738A114C915E52AE854E58F1FE4D902241AFECD50F2DEE0`.
- Commercial Distribution: `BLOCKED` / `DISTRIBUTION_LICENSE_PENDING`.

## I.8B24C performance and FSM correction

- Full suite: **177 passed, 0 failed**, one existing fitz deprecation warning.
- Root cause: quadratic nested segment-ratio matching in large replacement blocks.
- 500-page synthetic pipeline: approximately **20.84 s before** and **0.334 s after** the targeted optimization.
- GUI progress now reaches 100% only after `QThread.finished`; cancellation discards pending results and X-close waits for cooperative worker termination.
- No detection thresholds, normalization rules, PDF parser or Word-marker behavior were changed.

## I.8B26C Sensitive Language Marking

- Added `data/examples/sensitive_words_da.csv` with single words and multi-word expressions, all using yellow highlighting.
- Reused `parse_terms`, `find_matches`, `mark_docx` and the existing separate-output/report workflow.
- Added tests for list content, Unicode/case-insensitive whole-word matching, phrase matching, source preservation and the Text Marker action.
- Full suite: **180 passed, 0 failed**, one existing fitz warning.

## I.8 repository synchronization checkpoint

- Branch: `feature/text-tools-v0.5`; latest implementation commit: `5bc6de5`.
- Full automated suite: **180 passed, 0 failed**, one existing upstream fitz warning.
- CI: `.github/workflows/test.yml` runs the full pytest suite on Windows/Python 3.12 for push and pull request.
- Latest TEST.exe: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 72,243,957 bytes, SHA-256 `43ACE2DAD7BBFEFAE488EFC62C8EC79E23AF71B52E9D3A73703B033831641448`; startup smoke-test passed.
- Remaining gates: manual Windows/Word acceptance and PyMuPDF commercial licensing.

## I.8R test-plan revision

The new master plan, FSM plan, traceability matrix and UAT plan are linked from `README.md`. The baseline remains **180 passed, 0 failed, 1 upstream fitz FutureWarning**; the warning is documented and no PDF parser behavior was changed to suppress it. CI run 49494187365 independently verified the baseline green.

## I.8B24C final stabilization

- Performance rerun totals: 10 pages 364.67 ms; 100 pages 106.01 ms; 300 pages 209.35 ms; 500 pages 310.57 ms. The 10-page run includes warm-up.
- New TEST.exe: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 72,243,994 bytes, SHA-256 `2A290986A680A7C84ACDB46E71DCA41375C8D65511C9C83C4F54A4E4BF422EA3`, source commit `6b8c8cf`.
- Build environment: Python 3.12.14, PySide6 6.7.3, Shiboken6 6.7.3, PyInstaller 6.11.1, pypdf 7.3.1. Package startup smoke-test passed for five seconds.
- Automated result: **180 passed, 0 failed, 1 known fitz FutureWarning**. Manual packaged analysis/cancellation/X-close/restart, Word and six-language click-through remain Henrik acceptance tests.

## Translation lookup

- Added two automated tests for `.xlsx` Source/Translation loading, Unicode/case-insensitive matching and longest-expression priority.
- Full suite after the feature: **182 passed, 0 failed, 1 known fitz FutureWarning**.
- A source-level integration check loaded the supplied 8,788-entry unique dictionary and rendered matching links for a DOCX. The new TEST.exe was built and started successfully.
- Final TEST.exe from commit `c935e42`: 72,363,794 bytes, SHA-256 `6D17BD1776595DB37869919168B0A03ED5428D2123FE63837AB4B0CABC4FDE9E`; separate-process startup remained alive for five seconds.
- Direct hover in Word/Acrobat is not claimed. The delivered fallback is a local read-only viewer with click-to-translate behavior; a future Word Office add-in may add selection-based integration.
- DOCX comment-copy regression: 3 translation-lookup tests pass, including source byte preservation and native `word/comments.xml` verification. Word’s visual comment presentation remains a manual acceptance item.

### I.8B28B extended terminology lookup

- Added direct and related-expression lookup. The related-expression option is enabled by default and can be disabled; direct complete-expression matches are never removed by stopword filtering.
- The inverted word index is reused while the dictionary remains loaded. Automated coverage includes direct words and phrases, related-only words, multiple translations, overlap, duplicates, Unicode, whole-word matching, toggling, popup content and native Word comments.
- Full suite after the menu and extended lookup changes: **184 passed, 0 failed**. The only runtime warning remains the upstream `fitz` deprecation warning; the cache-directory permission warning is environment-specific.
- The local viewer provides mouseover after 350 ms and click as fallback. Native Word comments remain dependent on Microsoft Word’s version and review-pane/user settings; direct Word mouseover is not claimed. Acrobat integration remains out of scope.
- Manual Windows/Word acceptance and the new packaged build remain the next gate. `DISTRIBUTION_LICENSE_PENDING` is unchanged.
- Packaged build from commit `d6a61bf`: `dist/Nenolink-Text-Tools-0.5-TEST.exe`, 110,842,955 bytes, SHA-256 `3262C8E6D043272D51BE627D6FE831166DDF0403EFE04814B0123C79ED61CB4A`. Five-second startup smoke-test passed; direct Word visual acceptance is still pending.

### Testgrundlag

Kernemodellen blev testet i repositoryets Python 3.12-miljø. PDF-afhængigheden PyMuPDF er deklareret i `pyproject.toml`, men var ikke installeret i det aktuelle miljø; reel PDF-udtrækning og Windows-pakket test er derfor ikke markeret som bestået.

### Resultat

De nye deterministiske modeltests og den faktiske eksempelpar-test bestod. Hele suiten bestod med 164 tests og to kendte pytest-advarsler. Windows-processmoke-test bestod i 8 sekunder, og GUI-testen med **Indlæs eksempelpar** gav 4 fund.

I.8B tilføjede OOXML-markeringstesten; den kontrollerer, at en ny DOCX har `w:highlight`, at originalen er byte-identisk, og at outputtet er et læsbart ZIP-baseret DOCX.

I.8B2-regression: den tidligere ugyldige hex-værdi i `w:highlight` er erstattet af `w:shd/w:fill`. `document.xml`, relationships og `[Content_Types].xml` parses med lxml; eksempeloutputtet indeholder synlig shading, og original-DOCX’en er byte-identisk. Manuel åbning i Microsoft Word uden reparationsdialog afventer stadig.

I.8B3: eksempelparrets manglende tekst får pink kontrolanker på DOCX-afsnit 3, mens teksten ikke indsættes. Status er “Pink anker uden kommentar”; Word-kommentarer er ikke genereret, fordi de ikke er valideret sikkert.

I.8B5: eksempelparret giver `ANCHOR_COMMENTED`; `comments.xml`, relation, content type, `commentRangeStart`, `commentRangeEnd` og `commentReference` er valideret. Den nye regressionstest kontrollerer kommentarens fulde manglende PDF-tekst.

I.8B6: eksempelparret giver to udeladelsesfund på PDF-side 1 og 3. Begge får pink anker, unik kommentar-ID og verificeret kommentarstatus; `Afrejsen` udskilles ikke længere som del af et ændret tekstfund.
I.8B7: `EXTRA_TEXT` markeres med gul `w:shd` og får en separat verificeret Word-kommentar. Overlappende gentagelsesfund må ikke flytte den gule markering; hvis et run allerede er optaget, rapporteres det pågældende fund som manuel kontrol frem for falsk `MARKED`. Originalfiler kontrolleres som uændrede.
I.8B8: regressionstesten genåbner den gemte DOCX som ZIP/XML og kontrollerer, at pink og gul `w:shd` stadig findes efter kommentarindsættelsen, samt at alle tre kommentarer og deres relationer er bevaret.
I.8B9/I.8B10: historisk sammenligning viste, at den tidligere fungerende metode brugte `w:val="clear"`; run-testen kontrollerer nu pink `FF99CC` og gul `FFF2CC` med `clear` efter kommentarindsættelse. Visuel åbning i Microsoft Word med kommentarpanelet lukket er ikke udført og står som åben manuel accepttest.

### Begrænsninger

OCR, automatisk rettelse og Word-kommentarer er ikke implementeret i v0.1. Launcherens eksisterende 12 liste-moduler er bevaret; PDF-DOCX-kontrollen har en selvstændig launcherknap, så den ikke åbnes via Indstillinger eller kun via Hjælp.
I.8B11: den nye isolerede farvemotor testes med fire uafhængige afsnit og præcise runs. A/B/C-fixtures er genereret; A (farver alene) og B (farver + kommentarer) er XML-validerede, men ikke manuelt åbnet i Word i dette miljø. C er genereret fra det eksisterende eksempelpar.
I.8B12: 168 automatiserede tests består. Farvemotoren verificerer de fire `w:highlight`-farver på præcise runs før og efter kommentarindsættelse. Visuel Microsoft Word-accept er ikke udført og er fortsat åben.
I.8B13: 168 automatiserede tests består efter præcis run-verifikation. Eksempelparrets overlappende CHANGED/REPEATED-fund registreres som manuel kontrol med prioritet, mens kommentarer og højere prioriterede highlights verificeres separat. Visuel Word-godkendelse er fortsat afventende.

I.8B21: 169 automatiserede tests består. Standardflowet opretter nu kun korte farvede kontrolmærker (`w:color`) som separate runs og tilføjer ikke nye tekst-highlights eller shading til originalteksten. HTML-rapporten medtager markeringsværdierne. Windows-opstart smoke-test bestod; manuel visuel Word-kontrol er ikke udført og står derfor fortsat som afventende.

I.8B22: 170 automatiserede tests består. Kommentarvalg er testet for `Alle fund`, `Kun væsentlige fund` med tærskel `Mellem` og `Ingen`. Kommentarernes fund-ID verificeres i den gemte DOCX, mens kontrolmærkerne fortsat er farvede tekst-runs uden ny baggrundsformatering. Manuel Word-/mouseover-test afventer.

I.8B23: Stabiliseringsgennemgang af PDF–DOCX-beskrivelse, seks manualversioner, Ordlister og regler samt Promptbibliotek. Ingen analyse-, database- eller FSM-motorer er omskrevet. Promptbiblioteket dokumenteres som lokal prompttekstlagring uden integreret AI-tjeneste. Åbne problemer: manuel Microsoft Word-/mouseover-accept og fuld visuel gennemgang af alle moduler på alle seks sprog.
I.8B16: regressionstest dækker retteversion, entydige kontrolnoter, sikker fjernelse, bevaret originalfil og ny ren DOCX. Automatisk Word-åbning uden reparationsdialog og manuel brugeraccept af rettearbejdsgangen afventer.
# I.8B28B.1 mouseover popup stability

- Replaced the transient tooltip display with a non-modal, scrollable popup. Opening remains delayed by 350 ms; closing is delayed by 500 ms and is cancelled when the pointer returns to the marker or popup.
- The popup is kept alive while hovered, does not take focus, and the previous popup is closed before a new marker’s popup is shown. Click lookup remains unchanged.
- Added Qt regression coverage for lifecycle timing, persistence/controlled close and rapid replacement. Targeted result: **6 passed**.
- The 111 MB build size is not caused by the popup hotfix. The previous 72 MB artefact was produced with an older PyInstaller/dependency environment; the current build includes a newer PyInstaller 6.22.3 environment and packages the existing PySide6, pandas, numpy, lxml, openpyxl, fitz/pypdf and related native libraries. No library was removed without verification.
- New build from `ee30b45`: `dist/Nenolink-Text-Tools-0.5-TEST.exe`, 110,845,352 bytes, SHA-256 `D89298BB3C533690B4F40BA91C90CCF0C66906E2ADA39620185A5744F99E2C69`. Startup smoke-test remained alive after five seconds.
# I.8B24D PDF–DOCX marking regression

- Root cause: a global `used_runs` guard treated multiple findings in the same Word run/paragraph as duplicates, so only the first could receive a visible numbered marker/comment.
- The guard was removed for export anchoring. Each accepted finding now gets its own numbered marker; output validation counts generated `marker-id` attributes before success is reported. Source DOCX remains untouched and `Åbn Word` uses `marked_path`.
- Synthetic export coverage: 10, 100, 1,000 and 2,000 findings; targeted result **16 passed**. Counts of analyzed, accepted, marker and comment records are asserted equal; no omitted findings occurred.
- Full suite result: **189 passed, 1 unrelated failure** in the existing offscreen clipboard test `test_csv_example_library_has_five_types_and_local_prompt_copy`. The PDF–DOCX tests pass. This is reported as PARTIAL pending a clean environment rerun.
- Build from `c39ac74`: `dist/Nenolink-Text-Tools-0.5-TEST.exe`, 110,845,406 bytes, SHA-256 `9B7148833BBD309F28DE9E627493362DAA8FF777868D429816BE0BC5E4710DF4`. Five-second startup smoke-test passed.
# I.8B24E alignment review

Manual acceptance is recorded as **FAIL** for the reported novel case. Analysis found a flat normalized line/paragraph `SequenceMatcher` pipeline with no structural PDF metadata and no explicit 1:N/N:1/N:M alignment. The likely cause is a combination of granularity mismatch, discarded structure and overconfident opcode classification. See `V05_PDF_DOCX_ALIGNMENT_REVIEW.md`. No customer document was uploaded and no motor rewrite was performed.
# I.8B24E.1 Structured Document Model

E.1 targeted tests: **4 passed**. Full-suite verification is required after the documentation and implementation commit; known `fitz` deprecation and pytest cache-permission warnings remain environmental/upstream. No new runtime dependency was added.

Build from `98d9641`: `dist/Nenolink-Text-Tools-0.5-TEST.exe`, 110,845,385 bytes, SHA-256 `7ED4A7B205C7A9BD82F50EBABC3538BF68EF2B33DF4D3AA2B4ADE27310FB4B57`. Five-second startup smoke-test passed. The first build attempt was blocked by a stale local process; the retry succeeded.
# I.8B24E supplement

E.1 now represents visual lines, manual line breaks, paragraph boundaries, pages and blocks independently of word sequence, with raw/normalized character offsets and token indices. The future E.4 categories `MISPLACED_LINE_BREAK`, `MISPLACED_PARAGRAPH_BREAK` and `PARAGRAPH_SPACING_DIFFERENCE` are specified but not implemented.
# I.8B24E.2 Sequential Alignment

Targeted E.2 result: **4 passed**. The engine is independent of GUI, comments, markers and finding classification. `ALIGNMENT_UNCERTAIN` is qualitative only and cannot authorize export under Strict Finding Policy. Full-suite verification follows the implementation commit.
# I.8B24E.2.1/E.3

The fixture quality gate records TP=2, FP=0, FN=0, precision/recall/F1/position accuracy 1.0. E.3 targeted tests cover strict identical-text suppression, concrete token differences, weak/unmatched diagnostic-only behavior, ligatures and Unicode. Customer reference files were unavailable locally.

Isolated synthetic scale run (10/100/175/300/500 pages) recorded extraction-model/normalization-model/alignment times of 2.20/0.59/3.62 ms, 5.80/2.55/2.00 ms, 9.34/5.17/4.05 ms, 16.78/7.78/7.01 ms and 28.15/15.15/11.28 ms; RSS ranged from 23.6 MB to 26.0 MB. These measurements exclude real PDF parsing and are diagnostic only.
# I.8B24E.4 Structural Integrity

Implemented boundary-only structural findings and reversible, non-mutating correction plans. E.4 does not modify DOCX files or create Word markers. E.9 controlled correction is added to the roadmap.
# I.8B24E.5–E.7

E.5 strict projection and E.6 real synthetic PDF/DOCX evaluation pass their scoped tests. E.7 is blocked by the unresolved mapping between stable structured positions and the legacy numeric DOCX run exporter. The customer reference chapter is unavailable; manual UAT remains pending.
# I.8B24E.7.1

Resolver targeted tests: **3 passed**. It resolves multi-run raw spans and rejects identity, text and context mismatches. No physical document mutation occurred.
# I.8B24E.7.2

Adapter regression: **1 passed**. `RESOLVED` positions export to a separate DOCX; rejected positions remain diagnostic-only. Final runtime integration and TEST.exe are not claimed because exact run/character placement and native structural comments remain incomplete.

Final adapter verification: **215 passed, 0 failed**. The writer now splits a run at the verified character offset, preserves the remainder and inserts a numbered marker with native structural comment; output XML validates marker and comment counts. Build from `77f7a93`: `dist/Nenolink-Text-Tools-0.5-TEST.exe`, 110,845,385 bytes, SHA-256 `7ED4A7B205C7A9BD82F50EBABC3538BF68EF2B33DF4D3AA2B4ADE27310FB4B57`. Five-second startup smoke-test passed.
# I.8B24E.7 UAT-failure follow-up

The reported UAT remains **FAIL**. The tested TEST.exe was built from the
previous adapter build and still uses the legacy GUI analysis/export path;
the new E.5–E.7 structural motor is not the active GUI motor. Existing
comments saying “Mulig udeladelse” therefore originate from the legacy writer,
not from the strict structural projection.

The root cause found in the new model was also corrected: PyMuPDF visual lines
were previously stored only as `visual_line` and then excluded by E.4. The
structured extractor now promotes only sentence-like lines with combined
punctuation, casing and geometry evidence to inferred `line` boundaries.
Ordinary visual wrapping remains excluded. A real PDF fixture with the two
reported sentence patterns now retains two structural candidates; no text
finding is produced by the structural test path. This does not constitute
manual Word/EXE acceptance.

The planned E.9 item “Controlled Paragraph Formatting Normalization” was added
to the roadmap only; it is not implemented.

## Confirmed formatting observation

Word formatting marks confirmed that the reported short visual lines do not
contain manual line breaks or paragraph breaks at the wrap positions. They are
therefore not evidence of missing DOCX boundaries. The E.9 design now requires
inspection of paragraph indentation, effective width, inherited styles,
section margins/columns, text boxes and frames before any structural finding is
created. Formatting-induced layout is a separate diagnostic category; no
automatic removal or normalization is implemented in E.7.

