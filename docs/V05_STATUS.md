# Nenolink Text Tools v0.5 status

## Phase I.7.7L documentation increment

- The existing single combined HTML guide remains the source for all 13 modules and now documents the actual Terminology and PDF–DOCX workflows in Danish, English, French, Swedish, Norwegian Bokmål and German.
- Terminology guidance covers concepts, terms, translations, synonyms, `Hello`/`Hej`, direct example loading, new concepts, adding terms, definitions, subject fields, statuses, project links, CSV import/export and the complete ten-column canonical schema.
- Module introductions and right-side contextual help use the same localized workflow vocabulary; internal CSV field names, database fields and IDs remain unchanged.
- Regression coverage verifies that all six generated HTML guides open, contain the six-language Terminology workflow and preserve the canonical CSV description. English and French are checked for Danish workflow fragments.

## Phase I.7.7M terminology dialog increment

- The new-concept dialog labels its required first field `Begreb`; the value is still stored as the first term under the generated concept and term IDs.
- The add-term dialog shows a read-only `Valgt begreb`, its readable term and concept-ID tooltip, and labels the input `Ny term`. Its action is localized as `Tilføj term`/`Add term` and equivalent six-language labels.
- The selected concept ID is captured before the dialog opens, so filtering or selection changes cannot attach the new term to a different concept. After saving, the new term is selected and visible.
- Full regression suite after the increment: **142 passed, 0 failed**, with one PytestCacheWarning caused by workspace cache permissions.

## Phase I.7.8 terminology sets

- Added a separate read-only terminology-set comparison layer for one to five canonical UTF-8 CSV files, including BOM and comma/semicolon input.
- Added union and intersection operations with normalized language/term keys, preserved source spelling, source counts and conflict reporting for differing definitions or statuses.
- Added the Terminologisæt workflow and three bundled example glossaries. Example loading is idempotent and never imports into or modifies the permanent terminology database.
- Result export is a separate traceability CSV; canonical database schema and existing CSV import/export remain unchanged. Invalid files, more than five sources and existing output files are rejected safely.
- Regression suite after I.7.8 implementation: **146 passed, 0 failed**, with one PytestCacheWarning caused by workspace cache permissions.

## Phase I.7.9A comparison engine

- Added a GUI-independent local CSV comparison engine for terminology, existing rule-pack schemas and expression/frequency word lists.
- Results use ADDED, REMOVED, MODIFIED and UNCHANGED with deterministic normalized keys, original row values, changed fields and structured duplicate/ambiguity warnings.
- Added reusable comparison fixtures for terminology, rules and word lists, including additions, removals, modifications, unchanged rows, Unicode and ambiguous terminology keys.
- No GUI, HTML report, database write or canonical schema change is included in this phase; those remain scoped for I.7.9B.
- Full regression suite: **152 passed, 0 failed**, with one PytestCacheWarning caused by workspace cache permissions.

## Phase I.7.9B comparison GUI and reports

- Added the standalone Filsammenligning window, accessible from Terminologi, with file type selection, example-pair loading, reference/new-file direction, validation status, status/search filters and complete-result export.
- Added sortable, contrast-aware status presentation and separate CSV/HTML reports. HTML values are escaped and exports ignore active GUI filters.
- Added Terminologisæt integration for comparing exactly two selected sources without changing the existing set result or permanent terminology database.
- Added regression coverage for report escaping, UTF-8 BOM, filters, examples, and full-result export. GUI and report localization remains aligned with the existing six-locale catalog.
- Full regression suite: **153 passed, 0 failed**, with one PytestCacheWarning caused by workspace cache permissions.

## I.7.9B example-pair addendum

- Filsammenligning now exposes **Indlæs eksempelpar**. Selecting Terminology, Regler or Ordliste loads the matching pair from `data/comparison_examples/` without a file dialog and calculates the result immediately.
- The two filenames, row counts, colored result table and CSV/HTML export remain available. The example files are bundled as data and are never imported into the permanent terminology database.

## I.7.9C navigation and example loading

- Filsammenligning is now available from the relevant Word Index and Glossaries & Rules module introductions while preserving the selected navigation row; Terminology retains its in-module action.
- Example-pair loading uses the packaged-resource root (`sys._MEIPASS` when frozen), validates all three file types, calculates immediately, reports counts/status and enables export only after success.
- Navigation, automatic example loading and result-table population are covered by GUI regression tests. Full suite: **156 passed, 0 failed**, with one PytestCacheWarning.

## I.7.9D layout and readable comparison values

- Settings now uses an expanding workspace with wider fields, flexible form growth and preserved dark-theme compatibility.
- File comparison now renders field-based values instead of Python dictionaries and provides a read-only side-by-side detail panel for changed fields.
- Status colors are applied primarily to the status column, with contrast-aware text and unchanged source/report values.
- Regression coverage verifies readable values, detail-panel read-only behavior, report escaping and flexible Settings layout.

## Documentation and test-report policy

- The single generated six-language HTML manual remains the user-facing documentation source for all 12 modules, including Terminologisæt and Filsammenligning.
- Technical comparison architecture is documented in `docs/V05_COMPARISON_ENGINE.md`.
- Verification history and approval distinctions are maintained in `docs/TEST_REPORT_V05.md`; automated tests, Windows smoke-tests and manual acceptance are not conflated.

## Phase B — terminology data model and persistence

- Branch: `feature/text-tools-v0.5`
- Phase A: `3b178ad5f2da485a48bfee94bfe14543d566450f`
- Phase B implementation: pending commit
- Schema version: **2**
- Automated suite: **55 passed, 0 failed**

Implemented: Qt-independent SQLite terminology repository, normalized BCP 47 tags, concept/term CRUD, multilingual terms, explicit statuses, sources, client/project associations, deterministic search/filtering, possible-duplicate detection, foreign keys, transactions, integrity checks, v1→v2 migration with backup, unsupported-newer-schema rejection and backup API.

Not implemented by design: GUI, CSV import/export, TBX, TMX, XLIFF, Prompt Builder, scanner projection and AI integration.

Known limitation: migration backups are retained beside the database and are not automatically rotated. Scanner integration has only a read-only `TerminologyProjection` boundary; no terminology record can affect existing scans.

## Phase C — terminology GUI and CSV

- Terminology workspace added to AppShell and uses the Phase B SQLite repository as its sole storage.
- GUI supports concept browsing/search, multilingual terms, status editing, definitions, subject fields, deletion confirmation and CSV import/export.
- CSV supports UTF-8/BOM, comma/semicolon delimiters, quoted fields, deterministic canonical export, filter export and overwrite protection.
- Automated suite: **59 passed, 0 failed**.
- Remaining limitation: the GUI import action currently auto-maps canonical headers; a full interactive customer-column mapping/profile dialog and row-by-row preview is still outstanding.

## Phase C completion

- Terminology route is available from AppShell and backed by `TerminologyRepository`.
- Canonical CSV preview/import/export is implemented with validation, transaction rollback and no-overwrite export.
- Complete suite: **59 passed, 0 failed**.
- Windows TEST EXE built successfully; the packaged process was started and remained responsive. GUI route verification is automated; direct packaged click-through of the Terminology page remains limited by the current desktop automation session.

## Phase C2 — module introductions and guided mapping

- Added reusable `ModuleIntroduction` metadata component for all 12 navigation items.
- Added stable help IDs and offline `docs/manual/help.html` anchors, bundled by PyInstaller.
- Added centralized `0.5.0` version definition used by the application title.
- Added interactive CSV mapping dialog with language selection and validation, plus local mapping-profile persistence API.
- Complete suite: **61 passed, 0 failed**.
- Packaged build completed; process started responsive. Direct packaged click-through of the mapping dialog remains pending in this desktop session.

## Phase D — Prompt Builder

- Added Qt-independent deterministic FSM with explicit states, guards, Back, Reset, Edit and Save transitions.
- Added local PromptStore CRUD, search, duplicate and text export, with six initial review templates.
- Added Prompt Builder window in the Prompt Library route with task/language/domain/criteria/output steps, editable preview, clipboard copy and local save/reopen.
- Complete suite: **65 passed, 0 failed**.
- Final packaged build completed; the executable process started and remained responsive. Full wizard click-through remains pending in the current desktop session.

## Phase E — complete user experience

- Added two connected prose paragraphs for each of the 12 module introductions in all six locale resources, while retaining structured INPUT/OUTPUT/USE/WORKFLOW sections.
- Added Prompt Builder help anchor and documentation for templates, editing, saving, reopening, copying, confidentiality and limitations.
- Added generated concept-ID option to guided CSV import; explicit mapping remains required for term and language, and concepts are never silently merged.
- Added regression coverage: **67 passed, 0 failed**.
- Final packaged GUI click-through remains limited by the desktop session; startup is verified after the final build.

## Phase F — final GUI completion and Windows acceptance

- Added GUI mapping-profile save, select, compatibility validation and delete controls.
- Added explicit generated concept-ID import option and bundled DA-interference CSV example using the actual supported schema.
- Added linguistic-purpose prose and scanner/rule documentation anchors.
- Final automated suite: **68 passed, 0 failed**.
- Acceptance matrix: `V05_PHASE_F_ACCEPTANCE.md`.

## Phase G — release candidate acceptance

- Baseline verified on `feature/text-tools-v0.5`, local HEAD `cb311617928e83e7644ec392d2aa7b6e2dfec169` before Phase G changes.
- Complete automated suite: **68 passed, 0 failed** (one PytestCacheWarning due to cache permissions).
- Actual parser audit completed for Translation Risk, DA-interference and canonical v0.4 rule packs. Documentation now distinguishes their schemas and includes `interference.rules` and `tutorial.overview` anchors.
- Push was attempted and blocked by network connectivity; the exact error is recorded in the Phase G acceptance report. Remote synchronization is not claimed.
- Packaged startup can be verified, but full packaged GUI click-through and Microsoft Word visual acceptance remain pending in this desktop session.
- New RC artifact: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51,943,095 bytes, SHA-256 `DE5B5B1DFB3904B0D8F8A0A0FACCC6B9DD61FDA7E08A2BAE5487F1B5DF98F22C`; built from `830f4118e90d89e7ea0a84a16d4d316d63e26403`; separate-process startup remained responsive.
- Added the documentation coverage matrix in `V05_DOCUMENTATION_COVERAGE.md`. Danish and English now have module-specific linguistic input→processing→output prose; the four other locales remain flagged for native linguistic review.
- Rebuilt the v0.5 TEST executable from `2cc8a5a07d4305408697496a6256a412c5ce5a6d`: 51,947,631 bytes, SHA-256 `41266E96BDA8376F28090ED60A200262121B95F16FD87C78757B3B24072D065E`; separate-process startup remained responsive.
- Phase H added `V05_PHASE_H_WINDOWS_CHECKLIST.md` and expanded the three rule-schema procedures. Since the current HEAD is newer than the previous RC build, a fresh build is required for final provenance.
- Phase H RC build from `b3e930253a0b5951e98194f724a1b3cacb4899c`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51,947,979 bytes, SHA-256 `FE3D862F16FE2B0A2BA21DBF81352469C0D5E3FF190C525AA5A7EA6D1A4E0ACE`; separate-process startup remained responsive.
- Phase I added localized module-introduction action labels and the control inventory `V05_PHASE_I_CONTROL_INVENTORY.md`; full per-window locale cleanup and packaged click-through remain acceptance work.
- Phase I TEST build from `c590e90da66c2b57ed08a52d0d3fcc9e899f6d7e`: 51,948,592 bytes, SHA-256 `C534E9666768A4591743569BB452907C15E7FB91E20340418DEBE1AEDAF449B6`; separate-process startup remained responsive.
- Phase I.1 added direct risk-scanner file/result controls, a copyable Norwegian–Danish seven-column example, risk tutorial/manual anchors and regression coverage.
- Phase I.1 TEST build from `ffbaffc8cbd883719002f0c037661811333cef73`: 51,951,859 bytes, SHA-256 `E9AA1047087AFB8C60DE04EE3DEF7575B35FE6F257A32EF172DF7B401E4FB576`; separate-process startup remained responsive.
- Phase I.2 added shared compact result/help controls to Risk Scanner, Interference Scanner and Word Index. TEST build from `3f4bf2919acbae36dd92ca99ac0b8dbde2a33296`: 51,955,432 bytes, SHA-256 `18C799AE48CF6DB1A0605C6C311A929AC755BBCBC58E44AEDA6DCC24E375F8A8`; separate-process startup remained responsive.
- Phase I.3 repaired Prompt Library storage/UI integration, replaced Prompt Builder task IDs with Danish labels, and expanded offline manual/tutorial resources.
- Phase I.3 TEST build from `099e51cc512e725f88b5cb4a7f856b80419a2709`: 51,956,581 bytes, SHA-256 `6C967EFC86ED6309311E6A1AFC99001F45EF2A2F2A5AC4283DA28CA57C3C98CF`; separate-process startup remained responsive.
- Phase I.4 added visible built-in Prompt Library templates and the localization/documentation coverage report `V05_PHASE_I4_LOCALIZATION.md`.
- Phase I.4 TEST build from `9ecc1d8953c0737eb2cb7164bd94474eef6f07bb`: 51,957,036 bytes, SHA-256 `F827831D301C68FDB63E1A5C2C931AD7E347B1060E7985AC7C7A55525817562A`; separate-process startup remained responsive.
- Phase I.4.1 TEST build from `5feea0e4946c390d5cd7d56740f5fd9bfed3a5e4`: 51,961,602 bytes, SHA-256 `2776369D04354E404C169FE9F68B440648AB228D8E40EE0FC819ABBF11969D99`; separate-process startup remained responsive.
- Phase I.5 applied Danish navigation labels, removed the visible Phase D suffixes, and fixed export of the currently displayed prompt. TEST build from `c95196821167cbc84cf2a0c7c8290f8304964642`: 51,962,542 bytes, SHA-256 `C806631F78A36575DFB6034BB382F10ED13E8B415B4DFFE5F6E4095EEDA0973C`; separate-process startup remained responsive.
- Phase I.6 applied user-facing Danish navigation names and localized language-selector display names while preserving internal ISO codes. The final AppShell boilerplate fix is commit `9baa7cdcc007f1a6a6d6cf880ea591b277ff6320`.
- Phase I.6 TEST build from `9baa7cdcc007f1a6a6d6cf880ea591b277ff6320`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51,963,963 bytes, SHA-256 `29B78E9DE280C118A61FBC82C92CE6AAEA0518ED3DCC06710E1A076255C65AAF`; separate-process startup remained responsive.
- Phase I.6 automated regression suite: **76 passed, 0 failed**, with one PytestCacheWarning caused by workspace cache permissions. Full six-language secondary-window localization, packaged GUI click-through, and Microsoft Word visual acceptance remain pending and are not claimed as passed.
- Phase I.6.2 increment: runtime module-introduction refresh and localized built-in Prompt Library names were implemented. Automated suite: **77 passed, 0 failed**. Acceptance details are in `V05_PHASE_I62_ACCEPTANCE.md`; six complete manuals/tutorial sets and packaged/Word acceptance remain open.
- Phase I.6.2 TEST build from `29dd6a69bba119d09e2537752aaa1f6261de5c24`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51,966,000 bytes, SHA-256 `6721365D5744AFF8787F570429452170A8D0FBAEAABFE908AEF9C68C169FFB46`; separate-process startup remained responsive.
- Phase I.6.2b added Swedish, Norwegian Bokmål, German and French manual/tutorial source resources, localized manual resolution and an expanded coverage matrix. Full secondary-window localization and native linguistic approval remain open. TEST build from `252df7c698cd8275e776a0eda6f224a3d33ed769`: 51,976,532 bytes, SHA-256 `B5BA74A86A594D9B141EC8349AD45F3E0CB2FB0CA547A0E755E329D499631F79`; separate-process startup remained responsive.
- Phase I.6.2c added the shared secondary-window UI catalog and localized core controls. Full suite: **79 passed, 0 failed**. TEST build from `541b1d1d6535b5142575d3e272447885b9ce0bbb`: 51,978,448 bytes, SHA-256 `BEAF65E8DA0C7B57991418F7812424F0303FE9B6F3628C1C02D5E579B5BAA9FF`; separate-process startup remained responsive. Full interactive GUI and Microsoft Word acceptance remain NOT TESTED.
- Phase I.6.2d added six-locale fixed-string localization hooks for Risk Scanner, DA-interference, Terminology and Glossaries & Rules, plus parameterized window tests. Full suite: **80 passed, 0 failed**. TEST build from `5f2fcbd7032b25fe64cc5d3cd843d81c984b31a3`: 51,981,902 bytes, SHA-256 `39A7A9D315DD8550C93CD3A8273F4FF2D47A3219301B51246F8F0CE579533E96`; separate-process startup remained responsive. Full GUI click-through and Word acceptance remain NOT TESTED.
- Phase I.6.2e fixed AppShell navigation and context-panel labels for all six locale codes, including runtime language switching. Full suite: **83 passed, 0 failed** (PytestCacheWarning only). Source/build commit `fe2ac6ca3c6cf14ebd461b9a90a3da8b74bc1ab7`. Fresh TEST EXE: 51,987,920 bytes, SHA-256 `E0D3A01DA51807AFCF664F3AA5181A538D1B84A1C875AEC1BA2B8BA1F6AF577`; separate-process startup responsive. Packaged dashboard smoke test passed, but full six-language click-through and Microsoft Word remain NOT TESTED.
- Localization fix 1 (`0c7d5b418b6e80d97b3f3a860ab08e474b3d3f5b`) expanded the shared six-locale catalog to legacy Inventory, Rules, Terminology, Prompt Builder and related table/form controls; added visible AppShell and fixed-label regression tests. Full suite: **85 passed, 0 failed**. Fresh TEST build: 51,990,080 bytes, SHA-256 `297E7812C1DF37124D9513F5ADD9F17AC72B0E35B6E0DF7B403B3B8669744BCE`; separate-process startup responsive. Packaged Norwegian Bokmål AppShell smoke: PASS. Remaining dynamic legacy-window messages and five-locale interactive click-through are not claimed as complete.
- Phase I.6.2f (`f5551f3fa982d8f97f5e64c0882b7bf6cabb97ef`) localized dynamic scanner, project, rule-pack and Word Index messages through named message keys, with runtime-message regression coverage. Full suite: **85 passed, 0 failed**. Fresh TEST build: 51,991,720 bytes, SHA-256 `4A201BBCABF060A39BCAA41184BF02D2D52C19976226D47B0CD6C1B57220C1F5`; separate-process startup responsive. Full six-locale interactive secondary-window walkthrough and Word acceptance remain NOT TESTED.
- Phase I.6.2g (`3560b515f765205ee96ccbe024807621d1691328`) localized the remaining Terminology and Risk Scanner validation/error dialog titles and messages, including actual six-locale dialog tests. Full suite: **88 passed, 0 failed**. Fresh TEST build: 51,993,259 bytes, SHA-256 `FBE5059B8EEEFA40F6C10208452ACA7C0E7066B4E2A24974669E41158396E0B5`; separate-process startup responsive. Manual Windows and Word acceptance remain pending.
- Phase I.6.3 (`324598ea6ec60e25138bf53584a08ea4f9bc9470`) added compact pastel information cards, localized numbered on-screen guidance, module-aware right-panel context and cached module windows for field preservation across navigation. Full suite: **90 passed, 0 failed**. Fresh TEST build: 51,995,817 bytes, SHA-256 `7B5DB2A00F6EA4CEF0349E5D9B3896841DF9B2C58007C50C5A46D5D993E09043`; packaged Dashboard/Risk Scanner visual smoke passed. Full twelve-module/six-language manual walkthrough and Microsoft Word remain NOT TESTED.

## Phase I.6.3b — interaktiv trinvis vejledning

Implementeret lokalt: modulintroduktionerne åbner nu en modeless, scrollbar trinvis vejledning med Forrige/Næste, bevaret trinposition og konkrete kontrolnavne. Text Marker har seks trin, Projektworkflow har seks trin, og workflow-formularen ligger i en egen scroll-container. Der er tilføjet bundtede Text Marker-eksempler (`data/examples/textmarker_sample.docx` og `textmarker_terms.txt`).

Verifikation: `93 passed` lokalt med `QT_QPA_PLATFORM=offscreen`. Ny EXE blev bygget fra commit `3a7daee9c0575d2d6174624c60efde7404338227` med Python 3.12.14 og PyInstaller 6.11.1. Filstørrelse er 52,038,454 bytes; SHA-256 er `A0902080817556A8C938A9CE97E38EC8FF9731C4269C5AB7D0476613DD374E8B`. GUI-processen startede som separat Windows-proces; CUA kunne ikke indeksere vinduet i denne kørsel, så visuel navigation og screenshots er ikke markeret som gennemført.
## Phase I.6.3c — layout og konkrete brugerprocedurer

StepGuide viser nu konkrete eksempel- og fejlfindingstekster, lokaliseret på seks sprog. Text Marker-vejledningen har handlingerne `Vis eksempel` og `Gem eksempel som…`, der åbner eller kopierer de bundtede DOCX/TXT-eksempler. Der er tilføjet regressionstest for de seks sprogs Text Marker-vejledning.

Verifikation: `94 passed`. Ny EXE fra commit `c6b0cc1ee6a8f75b76fbb43f85a049e76365d0af`, 52,040,229 bytes, SHA-256 `51E06AD5018492A6BB04A25F16EC5FB4B769965F7B0AC6111725223206470227`. Pakket processtart er ikke visuelt navigeret i CUA; screenshots og Microsoft Word-kontrol er derfor fortsat ikke testet.
## Phase I.6.3d — layout og trin-specifik fejlfinding

Modulintroduktionerne bruger nu 12 px top/side-margin, ensartet 10 px spacing, `SetMinimumSize` og naturlig widgethøjde uden stretch. StepGuide har kompakt resizable standardstørrelse og konkrete fejlfindingstekster for Text Marker og Project Workflow.

Verifikation: `96 passed`. EXE fra commit `8167a083556b817ebb500ff610628dce787768d0`, 52,042,127 bytes, SHA-256 `2A75212189A753061D50280361A872A7C3DE52252EF1821803EE3C1422AEF817`. Pakket visuel kontrol og screenshots er ikke gennemført i CUA; Microsoft Word er ikke testet.
## Phase I.6.3e — termlisteformat og eksempler

Trin 2 i Text Marker dokumenterer nu parserens faktiske format: TXT/MD bruger én term pr. linje, mens CSV kræver `expression` og accepterer valgfrie `category`, `color` og `enabled`. Der er tilføjet `data/examples/textmarker_terms.csv` med fem gyldige termer og et detaljeret dansk tutorialsafsnit med tabel og eksempler.

Verifikation: `97 passed`. EXE fra commit `4912be5f4abdb89bd8c396973decb9733e61b8c4`, 52,044,186 bytes, SHA-256 `F76ED5E92FD2813CE8955E1F3254F522D920FCFC59BA7FA4C16B1BF069FD7E34`. Pakket GUI og Microsoft Word er ikke manuelt testet.
## Phase I.6.3g — CSV-eksempelbibliotek og lokale AI-prompts

Tilføjet fælles bibliotek med validerede eksempler for Text Marker, Translation Risk Scanner, DA-interferens, canonical rule packs og terminologi. Tilføjet offline HTML-oversigt med faktiske kolonner og en lokal prompt til CSV-generering. Der er ingen AI-upload eller API-integration.

Verifikation: `98 passed`. EXE fra commit `30bcebe`, 52,046,899 bytes, SHA-256 `05B35C2AB0B4017702EE424D1A8ECAEC718475A92F1834CB964BD67AF71E651A`. Pakket GUI er ikke manuelt gennemgået.
## Phase I.6.3h — CSV-bibliotek GUI

Tilføjet `CsvExampleLibraryWindow` med fem kort: forhåndsvisning, Gem eksempel som…, Kopiér prompt, Vis kolonner og Validér CSV. Vinduet åbnes fra Hjælp og bruger de eksisterende eksempelfiler og parserfunktioner. Ingen fil importeres automatisk, og programmet uploader ikke dokumenter.

Verifikation: `99 passed`. EXE fra commit `e78f350a9f3a06cdbc5d0b79e85a0098130f88cf`, 52,053,189 bytes, SHA-256 `8A17504447AE6E185F8CAB5DCE15D3C5BCCE4E2418B9F1CB153549A9A9D8F9A1`. Pakket GUI er ikke manuelt gennemgået.
## Phase I.6.3j — lokaliserede CSV-prompts

Årsagen til blandede sprog var faste franske beskrivelser i `_ITEMS`, som blev genbrugt af alle locales. Promptbygningen bruger nu locale-specifikke beskrivelser og afslutninger; tekniske headere og værdier er uændrede. Vis prompt og Kopiér prompt bruger samme funktion.

Verifikation: `100 passed`, inklusive 30 kombinationer (5 skemaer × 6 sprog). EXE fra commit `449d8e72b0af8ae78b18461125a771baab72b69a`, 52,054,920 bytes, SHA-256 `60D941CF7D9D0AEBD95E11AB75935777B27EBBD8D26FCF064F10C53249BF0142`. Pakket GUI er ikke manuelt testet.
## Phase I.7.1 — Text Marker layout og individuelle farver

TXT-termlister understøtter nu `udtryk%farve`; `%%` er escape for bogstaveligt procenttegn. Uden farve bruges `yellow`. CSV-kolonnen `color` fortsætter med at styre Word-fremhævningen via `TermSpec.highlight_color` og `w:highlight`. Trin 2 viser den faktiske palette dynamisk og med rigtige linjeskift.

Verifikation: `104 passed`. EXE fra commit `a20d469b7dfcc550a4df3255378e8ad0ee7b9111`, 52,056,063 bytes, SHA-256 `7D6BE44F26A91EA558CD301359EFDACC47C79F6E82B85AF4F4CC0A8E0BC14DD8`. Microsoft Word og OnlyOffice er ikke testet.

## Fase I.7.3A — fælles layout, konkrete vejledninger og eksempelfiler

Modulintroduktionerne bruger nu kompakte, indholdstilpassede kort uden `SetMinimumSize`, stretch eller faste minimumshøjder. Trinvis vejledning bruger eksplicitte modulspecifikke trin for alle 12 moduler og seks UI-sprog; de tidligere generiske fallback-tekster er ikke længere standard. Eksempelfiler kan kopieres til en bruger-valgt projektmappe via den fælles `copy_module_examples`-funktion, mens bundtede originaler forbliver uændrede. Tekst Marker, risikoscanner, interferensscanner, rule packs og terminologi har konkrete eksempelressourcer.

Automatiseret verifikation: `107 passed` (1 PytestCacheWarning om manglende skriveadgang til `.pytest_cache`). Den nye regressionsfil kontrollerer konkrete trin, seks sprog, eksempelfiler og byte-for-byte bevarelse af bundtede originaler. Ny build fra kodecommit `eb447787cbbe04654a9ebf70047251259a13d766`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 52.059.280 bytes, SHA-256 `65042D1BB277CE31E33E985A1DAEA7CB8779EF255F50C117EC7331EBA61A6564`. Pakket visuel GUI-kontrol, screenshots og Microsoft Word/OnlyOffice er ikke verificeret i dette miljø.

## Fase I.7.3C — Risk Scanner-eksempler og synlig dokumentation

Risk Scanner har nu to uafhængige synlige handlinger: `Kopiér eksempel-DOCX` og `Kopiér eksempel-CSV`. CSV-handlingen bruger fortsat det validerede syvkolonneformat og spørger før overskrivning; DOCX-handlingen kopierer `data/examples/risk_sample_no.docx`, en syntetisk norsk administrativ rapport med overskrifter, nummererede punkter, tabel og kontrollerbare risikoudtryk. Den samlede dokumentationsadgang vises som én `Vejledning og tutorial`-knap; de tidligere separate knapper er skjult og ikke længere placeret i layoutet. Introduktionskortene bruger fortsat indholdstilpasset højde og topjusteret tekst.

Verifikation: `109 passed` (1 PytestCacheWarning om skriveadgang til `.pytest_cache`). Den nye test kontrollerer eksempel-DOCX’ens struktur, mindst ti fund, to uafhængige eksempelknapper og én synlig dokumentationsknap. Pakket visuel Windows-kontrol og Microsoft Word/OnlyOffice er endnu ikke udført og skal markeres NOT TESTED.

TEST-build fra kodecommit `4506ecacad9d31a270c881881573eae09de75ed2`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 52.095.518 bytes, SHA-256 `E4A3D1D3CA55CA35C11691ED9AE1FD79C13DAF2C1B37435FD4DE2CB6F2DEB808`. Pakket visuel kontrol, screenshots og Microsoft Word/OnlyOffice er ikke udført i dette miljø.

## Kontrol af samlet vejledning — I.7.3C

Den samlede vejledning åbnes nu fra én `Vejledning og tutorial`-knap i sekundærvinduerne. Indholdet genereres lokalt fra StepGuide-modellen for det valgte modul og UI-sprog og indeholder alle trin med instruktion, eksempel, forventet resultat og trinets fejlfinding. Den genererede HTML gemmes kun som en lokal visningskopi i systemets midlertidige mappe; bundtede manualer og brugerens projektfiler ændres ikke.

| Modul | Antal StepGuide-trin | Alle trin i samlet vejledning? | Seks sprog OK? |
|---|---:|---|---|
| Dashboard | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Project Workflow | 6 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Text Marker | 6 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Translation Risk Scanner | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Language Interference Scanner | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Word Index | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| File Inventory | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Terminology | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Glossaries & Rules | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Prompt Library | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Settings | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |
| Help | 4 | PASS — automatisk kontrolleret | PASS — da/sv/nb/en/de/fr |

Verifikation: `111 passed` (1 PytestCacheWarning om manglende skriveadgang til `.pytest_cache`). Pakket visuel browserkontrol og Microsoft Word er ikke udført i denne kontrol.

## Fase I.7.3D — frisk TEST.exe

Build-kilde: `dce7b3f7ea0745ace8a4cb2e18d2e00e5be6f07f`. PyInstaller 6.11.1 / Python 3.12.14 inkluderede `data`, `docs/manual` og lokaliseringsressourcer via den eksisterende `build_v05.ps1`. EXE: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 52.098.077 bytes, SHA-256 `A528FDBFC7229ADA2284E6F556DE34DA9C2C48E8FB1D90176036077E127DD926`.

Pakket processtart blev kontrolleret: processen startede og forblev aktiv i fire sekunder uden rapporteret Python-traceback. Window-title kunne ikke aflæses i denne ikke-interaktive kontrol. Manuel Windows GUI, screenshots, Microsoft Word og OnlyOffice er `NOT TESTED`.
## Fase I.7.3E — samlet manual og GUI-oprydning

Audit: `ModuleIntroduction` er den eneste introduktionskort-implementering. Der blev ikke fundet `QSpacerItem`, `SetMinimumSize` eller faste højder i kortlayoutet; den resterende `addStretch` ligger kun i AppShells hjælpepanel/header og påvirker ikke informationskortene. Kortene bruger `QSizePolicy.Preferred/Minimum`, topjusteret indhold og ensartede små margener. Den fælles manual genereres fra StepGuide for alle 12 moduler og seks sprog med én navigationsmenu og modulankre. Sekundærvinduer bruger én `Vejledning`-knap.

Verifikation efter rettelse: `111 passed` (1 PytestCacheWarning). Pakket GUI, screenshots og manuel Windows/Word/OnlyOffice-kontrol er ikke udført endnu.

## Fase I.7.3F — layoutmåling og Sproginterferens-eksempler

Layoutårsagen var parent-layoutets fordeling af ekstra højde til kortwidgets uden eksplicit topjustering. `ModuleIntroduction` sætter nu topjustering på yderlayoutet og alle kortlayouts, samt `QSizePolicy.Preferred/Minimum`; kortene får ikke længere ekstra lodret plads mellem afsnittene. Regressionstesten måler faktiske geometrier efter layoutaktivering ved 760×480 og 480×300.

Sproginterferens har nu `Vejledning`, `Kopiér eksempel-DOCX` og `Kopiér eksempel-CSV`. DOCX-eksemplet er syntetisk dansk med overskrifter, afsnit, nummereret liste og tabel; CSV’en valideres med den eksisterende ni-kolonne-parser. Knapperne bruger aktiv projektmappe fra QSettings, ellers brugervalgt mappe, og spørger før overskrivning.

Verifikation: `114 passed` (1 PytestCacheWarning). Pakket visuel Windows-kontrol, screenshots og Microsoft Word/OnlyOffice er ikke udført.

## Fase I.7.4A — sikker outputgruppe i Sproginterferens

Årsagen til fejlen var, at scanneren afviste enhver eksisterende DOCX-, findings- eller summary-fil uden brugerbeslutning. `scan_and_write` understøtter nu eksplicit `overwrite=True` med backup/rollback af hele outputgruppen. GUI’en viser eksisterende fulde stier og tilbyder `Overskriv eksisterende resultatfiler`, `Gem med nyt navn` eller `Annuller`. Nummererede navne bruges kun til et nyt, ledigt outputgruppe-sæt.

Verifikation: `116 passed` (1 PytestCacheWarning). Tests dækker tom mappe, eksisterende enkeltfiler og samlet outputgruppe, overskrivning, bevarelse ved afvisning og inputbeskyttelse. Pakket GUI og Microsoft Word er ikke testet endnu.

Ny TEST-build fra kodecommit `a7abb48dc555884aaa3135e6ea4ce83a48db3a0b`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 52.136.821 bytes, SHA-256 `59EAC32890AB7169B2CB0027633F23307EE95028A2E24EF6CE7C849BC3E4236D`. Pakket processtart bestået i fire sekunder uden rapporteret traceback. Manuel Windows GUI og Microsoft Word er `NOT TESTED`.

## Fase I.7.3F — build

Kodecommit: `b55a29f2666d4c9ac4753e90e598748429dfde2a`. Ny TEST.exe: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 52.135.156 bytes, SHA-256 `60B27DC2E30E15EEA0CF9FD8BC46B408F50DBE083CE74DA69B4F33A0BEB82C28`. Pakket processtart bestået i fire sekunder uden rapporteret traceback. Manuel Windows GUI, screenshots, Microsoft Word og OnlyOffice er `NOT TESTED`.

Ny TEST-build fra kodecommit `4cbea07e0badfa1676bf55c0572458859f3bf36f`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 52.098.135 bytes, SHA-256 `414E26A369FE93653695C925ED589CE600B5110B1E9D4EF3AAB6ECA944FB4933`. Processtart bestået i fire sekunder uden rapporteret traceback; window title kunne ikke aflæses i den ikke-interaktive kontrol. Manuel Windows GUI, screenshots, Microsoft Word og OnlyOffice er `NOT TESTED`.

## Fase I.7.7A — transparent Terminology-CSV

Terminologis canonical CSV-format er nu eksponeret i GUI’en via `Vis filformat` og i den samlede vejledning. Den faste header er:

`concept_id,term_id,language,term,definition,subject_field,source_reference,approval_status,client_id,project_id`

Feltkrav og faktisk adfærd: `concept_id` er obligatorisk og skal være stabilt og unikt ved import; eksisterende IDs afvises, så import ikke overskriver poster. `term_id` er valgfri og genereres, hvis den mangler. `language` er obligatorisk, medmindre brugeren angiver Standard language i mapping-dialogen, og normaliseres som sprogkode. `term` er obligatorisk og ikke-tom. `definition`, `subject_field`, `source_reference`, `client_id` og `project_id` er valgfrie tekstfelter. `approval_status` er valgfri og accepterer kun `proposed`, `preferred`, `admitted`, `needs-review`, `deprecated` eller `forbidden`. Manglende obligatoriske felter, ugyldige statuser og ugyldige mappinger afvises før database-transaktionen.

Import læser UTF-8/UTF-8 med BOM og detekterer komma eller semikolon. Eksport bruger UTF-8 med BOM, komma og den faste kolonnerækkefølge. Flere termer/synonymer forbindes ved samme `concept_id`; de flettes ikke automatisk. Importfejl rapporteres som valideringsfejl, og en fejlfuld import efterlader ikke en delvist skrevet batch. Eksempeldatafilen `data/examples/terminology_import.csv` indeholder fem gyldige poster med danske og norske termer.

Automatiseret verifikation: `122 passed` (inkl. 6 nye Terminology-format-, import/eksport-, Unicode-, dublet- og guidekonsistenstests). Manuel Windows GUI, pakket Terminology-workflow og Microsoft Word er `NOT TESTED` i dette miljø.

Frisk build fra commit `6d2ba1bd32710ee359725f054f730050342a828d`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51.927.951 bytes, SHA-256 `0004F12F9B130EB1BABC5AE05D464C3FB9D0F862DAFE7E6B39A29435B57927CF`. Bygget med Python 3.12.14 og PyInstaller 6.11.1. Pakket processtart bestået i fire sekunder uden rapporteret traceback; visuel GUI, Terminology-workflow og Microsoft Word er `NOT TESTED`.

## Fase I.7.7B — forenklet Terminology og Projektworkflow

Terminology viser nu en valgfri projektkontekst, en direkte `Hent eksempel-CSV`-knap ved siden af importen og tydelige handlinger for manuel oprettelse, import, eksport og `Vis filformat`. Projektkonteksten ændrer ikke canonical CSV-kravene; `project_id` er fortsat valgfri ved import. Projektworkflow er opdelt visuelt i Projektoplysninger, Sprog og dokument, Regelpakker, Kør analyse samt Resultater og rapporter med konkrete hjælpetekster.

Den samlede Terminology-manual viser de ti canonical felter i en responsiv HTML-tabel med overskrifter, celleombrydning og skiftevis rækkevis baggrund. Eksempel-CSV’en kan gemmes direkte fra Terminology-vinduet, og den bundtede original ændres ikke.

Verifikation: `124 passed` (1 lokal `.pytest_cache`-advarsel). Frisk build fra commit `dabd12470f054dc45afffb3e950f9e554b9f72bc`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51.930.028 bytes, SHA-256 `55B6D054A8151AC905C5A174B99099A2BC9B6132A2B40EE5F701BD7947BA9A72`. Pakket processtart bestået i fire sekunder uden rapporteret traceback. Visuel GUI, Terminology-workflow og Microsoft Word er `NOT TESTED`.

## Fase I.7.7C — automatisk mapping af Terminology-eksempel

Årsagen til acceptancetestfejlen var, at `CsvMappingDialog` altid startede alle feltvælgere på `(ingen)`, selv når headeren allerede var den kendte canonical Terminology-header. Derfor blev `concept_id` og `term` ikke sendt videre til valideringen. Dialogen mappes nu automatisk på eksakte canonical kolonnenavne og viser mappingen, som brugeren fortsat kan kontrollere eller ændre. CSV-filer med andre headers bruger fortsat manuel mapping.

Importen accepterer fortsat UTF-8 med og uden BOM samt komma- og semikolonseparator. Den bundtede Terminology-eksempel-CSV importeres nu direkte med alle fem poster. Flere termer med samme `concept_id` i én import samles som flere termposter under samme concept; genimport af et allerede eksisterende `concept_id` afvises fortsat for at forhindre overskrivning.

Verifikation: `126 passed` (1 lokal `.pytest_cache`-advarsel). Frisk build fra commit `14be2c417af07ff92a803bd86e5ade0d21ec4aba`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51.930.525 bytes, SHA-256 `E9DB962C56156433D5A6EF437E4DD9D87A6E74BA150220C779EF727CD1C787B7`. Pakket processtart bestået i fire sekunder uden traceback. Manuel Windows GUI og Microsoft Word er `NOT TESTED`.

## Fase I.7.7D — synlig Terminology-import

Den tidligere brugerforvirring skyldtes, at `Hent eksempel-CSV` kun kopierede filen til disk, mens listen i Terminology ikke viste en forklaring ved tom database eller filterresultat. Efter import genindlæses data nu, filtrene nulstilles, første concept vælges, og en status viser de faktiske antal. En tom database viser `Ingen termer endnu...`; en skjult filtrering viser `Ingen resultater...` med knappen `Vis alle`. Projektfeltet bruges som eksplicit `project_id`-filter, men ændrer ikke det valgfrie CSV-felt.

Nye GUI-regressionstests dækker tomtilstand, import af fem poster, synlig liste, åbning af termer, filter-nulstilling og fastholdelse efter databasegenindlæsning. Fuld suite: `128 passed` (1 lokal `.pytest_cache`-advarsel).

Git-diagnose: TextMarker bruger `https://github.com/nenolinkdk/textmarker.git` som både fetch- og push-remote, Git Credential Manager er konfigureret som helper, og Git er `2.56.1.windows.1`. Den præcise push-fejl var `fatal: unable to access 'https://github.com/nenolinkdk/textmarker.git/': Failed to connect to github.com:443 after 53 ms: Could not connect to server`. `Test-NetConnection github.com -Port 443` fejlede også. Et Nenologi-checkout var ikke tilgængeligt under den delte Codex-workspace, så remote-/transportforskel dér kunne ikke verificeres; der er derfor ikke belæg for at konkludere, at credentials er årsagen. Fejlen er konkret netværksadgang fra dette Codex-miljø til GitHub over HTTPS.

Frisk build fra commit `10f8a8bb819ec6c204af3e70fa309c0e5aa66c75`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51.931.717 bytes, SHA-256 `47BB1FB01A6B157FB365D7690A7C6FF3297341D997BF1E7AD0BE2D974987BE51`. Pakket processtart bestået i fire sekunder uden traceback. Manuel Windows GUI og Microsoft Word er `NOT TESTED`.

## Fase I.7.7E — konsekvent modulnavigation

Årsagen til den funktionsløse `Åbn modul` i Indstillinger var, at Settings-introduktionen blev oprettet uden callback. Projektworkflowets indlejrede introduktion havde samme svaghed. Begge bruger nu den samme navigationsmodel: oversigten viser formål og vejledning, mens `Åbn modul` aktiverer det konkrete arbejdsområde. Settings fokuserer Projektindstillinger og viser en tydelig overskrift; Projektworkflow fokuserer den scrollbare formular og viser arbejdsområdets funktion i hjælpepanelet. De øvrige moduler, der har separate arbejdsvinduer, fortsætter med at åbne/genbruge disse vinduer.

Regressionstests dækker Settings- og Projektworkflow-navigation. Fuld suite: `130 passed` (1 lokal `.pytest_cache`-advarsel).

Frisk build fra commit `e1ae2243be71fe1d02f79afd00a1d85c2e28ea01`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51.932.484 bytes, SHA-256 `BCA01B9630E01362A4FC054AFC79EA0259481671B35881BFD307DD4FC828BC37`. Pakket processtart bestået i fire sekunder uden traceback. Visuel Windows-GUI og Microsoft Word er `NOT TESTED`.

## Fase I.7.7F — adskilte moduloversigter og arbejdsområder

Indstillinger og Projektworkflow bruger nu hver en lokal `QStackedWidget` med to eksklusive sider. Moduloversigten viser kun introduktion, input/output, trin og handlinger. Arbejdsområdet viser modulnavn, `Tilbage til oversigt` og de eksisterende formularer. `Åbn modul` skifter siden i hovedpanelet; det scroller ikke længere til en formular, der allerede er synlig. Qt-regressionstests måler den faktiske sidevisning før og efter skift samt tilbage-navigation.

Verifikation: `130 passed` (1 lokal `.pytest_cache`-advarsel). Frisk build fra commit `8a9d7fdbccfb01aa97e4f8b0227c5f8636f04164`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 51.933.032 bytes, SHA-256 `7EDD04C4F51A608EB972003D4D96266284DB40038088A6385B174BF7939ADA96`. Pakket processtart bestået i fire sekunder uden traceback. Manuel visuel Windows-GUI og Microsoft Word er `NOT TESTED`.
## I.8A PDF–DOCX Quality Checker

## I.8B24A PDF Silent Error Detection

Implemented as a separate GUI-independent diagnosis package with explicit extraction/classification states, raw and normalized page text, PyMuPDF-vs-pypdf comparison, structured findings, cancellation/progress callbacks and parser-error handling. The existing PDF–DOCX checker, GUI, database and FSMs are unchanged. PyMuPDF's AGPL/commercial-license issue is explicitly open for closed commercial distribution; pypdf is selected as the small BSD-3-Clause secondary parser. No OCR, GUI integration, automatic correction or replacement of the primary parser is included.

## I.8B24A.1 verification gate

The audit corrected deterministic finding IDs, state history/progress reporting and additional conservative duplicate/header/low-density/OCR-signal rules. I.8B24A.2 adds reproducible CER/WER metrics, native-inclusive child-process peak-RSS benchmarks, real malformed/encrypted fixtures and five pytest regression tests. The complete project suite now passes with **175 passed, 1 upstream fitz deprecation warning**. Technical acceptance is **PASS**; commercial distribution remains separately blocked by `DISTRIBUTION_LICENSE_PENDING` for PyMuPDF.

## I.8B24B GUI integration

Added standalone PDF-tekstdiagnose inside the PDF- og dokumentkontrol workflow. It supports local file selection, worker-thread analysis, cancellation, progress/status, filters, side-based details, CSV/HTML export, original-PDF opening and direct synthetic examples through the existing module. Existing PDF–DOCX comparison and Word marker/comment behavior remain unchanged. Full suite: **177 passed**. TEST.exe was built and smoke-started successfully. Commercial distribution remains `DISTRIBUTION_LICENSE_PENDING`; OCR is not implemented.

## I.8B24C performance and FSM correction

The early “100%/completed while still working” state was corrected: result publication and 100% now occur only after `QThread.finished`. Cooperative cancellation and X-close are documented in `docs/I8B24C_PERFORMANCE_FSM.md`. A quadratic large-block comparison path was optimized without changing rules; 500-page synthetic pipeline time decreased from about 20.8 seconds to 0.33 seconds. Full suite remains **177 passed**.

## I.8B26C Sensitive Language Marking

Added the bundled Danish `sensitive_words_da.csv` list to Text Marker and the CSV example library. The new action reuses the existing Unicode whole-word matcher and DOCX highlighter, uses yellow background, preserves the source and writes a separate DOCX. It is a linguistic warning only: no replacement, deletion, censoring, AI or database change. Regression suite: **180 passed**.

Implementeret som separat analysepakke og GUI med PDF/DOCX-valg, direkte eksempelpar, baggrundsanalyse, stabile fundfelter samt CSV/HTML-rapportering. PDF–DOCX-kontrol er nu modul 4 i hovednavigationen; de 12 eksisterende moduler er bevaret. PyMuPDF er installeret i både `.venv` og `.clean-build-venv` og medtaget i TEST.exe. OCR og automatisk rettelse er ikke med i v0.1.

I.8B tilføjer ny markeret DOCX-outputfil med OOXML-highlight og separat PDF/DOCX-visning. Originalfilerne ændres ikke; Word-kommentarer og automatisk rettelse er fortsat uden for scope.

I.8B2 rettede Word-reparationsfejlen: hex-farver blev flyttet fra ugyldig `w:highlight` til gyldig `w:shd/w:fill`. Outputtet valideres nu strukturelt før levering.

I.8B3 markerer sikre `MISSING_TEXT`-fund med pink kontrolanker på det tilknyttede efterfølgende DOCX-afsnit. Manglende tekst indsættes ikke, og kommentarer er bevidst ikke delvist implementeret.

I.8B5 tilføjer verificerede Word-kommentarer på pinke kontrolankre med `comments.xml`, relation, content type og kommentarreference. Kommentarens PDF-tekst bevares uændret.

I.8B6 udvider eksempelparret og alignmenten til to selvstændige `MISSING_TEXT`-fund på side 1 og 3 med to unikke kommentarer.
I.8B7 tilføjer verificeret gul OOXML-skygge og Word-kommentar for `EXTRA_TEXT`. Eksempelpassagen `Ekstra afsnit fra konverteringen.` søges som specifik passage, også når den deler DOCX-afsnit med et gentaget fund. Original PDF/DOCX ændres ikke; status og rapporter bruger den verificerede gemte outputfil.
I.8B8 verificerer, at kommentarindsættelse ikke rekonstruerer eller erstatter tekst-runs: eksisterende pink/orange/lilla/gule `w:shd`-elementer bevares i `document.xml`, og farveprioritet ved overlap er deterministisk.
I.8B9 blev efterfølgende undersøgt mod historik: den senest visuelt fungerende metode brugte `w:val="clear"` med eksplicit `w:fill`. I.8B10 er derfor rullet tilbage fra `solid` til `clear`; testen kontrollerer farve, pattern og konkret run-tekst. Manuel Word-kontrol med kommentarpanelet lukket er fortsat åben.
I.8B11 introducerer den isolerede `color_engine` uden kommentaransvar. Den bruger præcise run-tekster, eksplicit overlap-prioritet og `w:val="clear"`; A/B/C-testfiler ligger under `artifacts/i8b11_color_tests`. XML-testene består, mens manuel Word-godkendelse af A og B afventer.
I.8B12 skifter den isolerede farvemotor til permanente Word `w:highlight`-farver: `magenta`, `darkYellow`, `yellow` og `cyan`. Kommentarer indsættes fortsat separat, og manuel Word-godkendelse efter luk/genåbning afventer.
I.8B13 diagnosticerer hvert fund med DOCX-afsnit, run-indeks, Word-highlight, overlapprioritet og verificeret markeringstilstand. Farvemotoren er ikke omskrevet; output genereres fortsat fra original-DOCX, og overlap forklares eksplicit som manuel kontrol.
I.8B16 tilføjer retteversion og sikker oprydning: kontrolnoter identificeres med `QC_NOTE_<finding_id>`-bookmarks, og egne highlights markeres med et teknisk Quality Checker-attribut. Ren DOCX oprettes som ny fil; almindelig tekst i firkantede parenteser fjernes ikke.

I.8B21 ændrer standardkontrolkopien til korte, nummererede kontrolmærker som separate Word-runs med farvet `w:color`. Originaltekst får ingen ny `w:highlight`/`w:shd`; eksisterende formatering bevares. Word-kommentarer er fortsat valgfrie og aktiveret som standard i GUI'en. Visuel kontrol i Microsoft Word afventer manuel accept.

I.8B22 tilføjer valg af Word-kommentarer: alle fund, kun væsentlige fund eller ingen. Tærsklen for væsentlige fund er som standard `Mellem`. Kommentarer oprettes kun ved sikre tekst- eller afsnitsankre, og fund-ID medtages i både kontrolmærke, kommentar og rapport.

I.8B23 er en dokumentations- og produktmodningsgennemgang. PDF–DOCX-modulbeskrivelsen forklarer nu input, fund, kontrolmærker, kommentarvalg, sikkerhed, eksport og beskyttelse af originalfiler. De seks manualversioner er opdateret med den aktuelle I.8B22-arbejdsgang. Ordlister/regler og Promptbibliotek er gennemgået dokumentationsmæssigt; Promptbiblioteket er lokalt og ikke en AI-tjeneste. SDLXLIFF, nye databaseformater og større motor-/FSM-ændringer er fortsat uden for scope.

## I.8 repository synchronization checkpoint

Branch `feature/text-tools-v0.5` contains the implemented I.8B24A/.1/.2, I.8B24B, I.8B24C and I.8B26C work. Full suite: **180 passed, 0 failed**, with the existing upstream fitz warning. Latest TEST.exe: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 72,243,957 bytes, SHA-256 `43ACE2DAD7BBFEFAE488EFC62C8EC79E23AF71B52E9D3A73703B033831641448`; process-start smoke-test passed.

Technical Acceptance: **PASS** for implemented I.8 scope, with manual acceptance items documented separately. Commercial Distribution: **BLOCKED** by `DISTRIBUTION_LICENSE_PENDING` for PyMuPDF. `.github/workflows/test.yml` runs the full suite on Windows/Python 3.12. The checkpoint scan found no checked credential-pattern matches in tracked files. Unrelated generated files and prior user changes were not staged.

## Translation lookup

The new local lookup module reads the first worksheet's `Source` and `Translation` columns from `.xlsx`, supports DOCX/PDF/TXT input and shows a translation popup when the user clicks or hovers over a marked whole word or expression. Longest expressions are matched first, matching is Unicode-aware and case-insensitive, and duplicate translations are shown together. The original document is never modified. Direct hover inside Word/Acrobat is outside the public host APIs; this is the internal fallback. Final TEST.exe from `c935e42`: 72,363,794 bytes, SHA-256 `6D17BD1776595DB37869919168B0A03ED5428D2123FE63837AB4B0CABC4FDE9E`.
For DOCX, the module now also creates a separate copy with native Word comments containing the source expression and all translations. Comment balloon/card behavior remains controlled by the installed Word version and user settings.

## I.8R test-plan revision

The test governance is now centralized in `docs/MASTER_TEST_PLAN_V05.md`, `docs/FSM_TEST_PLAN_V05.md`, `docs/V05_REQUIREMENTS_TRACEABILITY.md` and `docs/UAT_PLAN_V05.md`. FSM coverage is reported separately from code coverage. Known gaps are manual Windows/Word/X-close/cancellation and six-language visual acceptance, confidential-data/network audit, and licensing; none are silently marked PASS. OCR and later I.9 work remain PLANNED.

## I.8B24C final stabilization build

Benchmark rerun: 10/100/300/500 pages = 364.67/106.01/209.35/310.57 ms total pipeline time. New TEST.exe built from `6b8c8cf`: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`, 72,243,994 bytes, SHA-256 `2A290986A680A7C84ACDB46E71DCA41375C8D65511C9C83C4F54A4E4BF422EA3`. Python 3.12.14, PySide6/Shiboken6 6.7.3, PyInstaller 6.11.1 and pypdf 7.3.1. Separate-process smoke-test passed for five seconds. Manual packaged cancellation, X-close, restart, Word and six-language acceptance remain open. `DISTRIBUTION_LICENSE_PENDING` remains in force.
# I.8B24E status

Manual acceptance of the reported 175-page PDF / 1,810-paragraph DOCX case is **FAIL**: the first reviewed chapter contained 12 reported omissions, none confirmed at the marked locations, while 21 structural breaks in the manually corrected version were not identified. Technical analysis is documented in `V05_PDF_DOCX_ALIGNMENT_REVIEW.md`; no alignment rewrite has been started.
# I.8B24E.1 status

E.1 Structured Document Model: **PASS for scoped implementation**. Raw/normalized traceability, PDF page/block/line structure, DOCX paragraph/run structure, reconstruction and validation are implemented. The legacy comparison engine remains active and unchanged.
# I.8B24E.2 status

E.2 Sequential Alignment Engine: **PASS for scoped implementation**. Ordered 1:1, 1:N, N:1, N:M/local block, unmatched and uncertain results are represented without error classification or Word projection.
# I.8B24E.2.1/E.3 status

E.2.1 fixture quality gate and E.3 strict text-integrity component are implemented. Unmatched/weak/uncertain relations are diagnostic-only; no GUI or Word projection is connected.
# I.8B24E.4 status

E.4 structural parser/transformation-plan engine is implemented without physical document correction. Visual line wrapping and uncertain structure remain diagnostic-only.
# I.8B24E.5–E.7 status

E.5 adapter: PASS. E.6 synthetic evaluation: PASS for available fixtures. E.7 runtime integration: BLOCKED pending a verified structural-ID to DOCX run position resolver; no unsafe mixed-result integration was made.
# I.8B24E.7.1 status

DOCX Position Resolver: **PASS for resolver scope**. Runtime GUI/export activation remains pending a resolver-backed export adapter.
# I.8B24E.7.2 status

Export adapter slice: **PARTIAL**. It exports only resolver-approved positions and preserves originals. Final GUI/runtime integration remains blocked by exact run/character placement and native structural comment verification.
# E.9B GUI-status

Formateringsdiagnose og kontrolleret normalisering er tilgængelig fra PDF–DOCX-vinduet. Diagnosen kan køres på DOCX alene; normalisering kræver eksplicit valg og gemmer en separat `_normaliseret.docx` samt ændringslog.
