# v0.5 Manual User Acceptance Plan

Run on Windows with a copy of the synthetic examples. Do not use customer documents. Record the date, build hash, actual result and PASS/FAIL/NOT TESTED for each case.

| ID | Module/action | Expected result | Status |
|---|---|---|---|
| UAT-01 | PDF–DOCX normal comparison | findings, reports and separate output; originals unchanged | NOT TESTED |
| UAT-02 | Long 500-page comparison | staged progress; 100% only after completion | NOT TESTED |
| UAT-03 | Cancel during analysis | “Annullerer” then cancelled; restart works; no partial valid result | NOT TESTED |
| UAT-04 | Close with X during analysis | controlled shutdown; no Qt-thread error or orphan process | NOT TESTED |
| UAT-05 | PDF text diagnosis | raw/normalized details, filters and CSV/HTML export work | NOT TESTED |
| UAT-06 | Corrupt/encrypted PDFs | controlled diagnostic result; original unchanged | NOT TESTED |
| UAT-07 | Word markers/comments | highlights/comments open in Word without repair prompt | NOT TESTED |
| UAT-08 | Sensitive words | Danish single/multi-word terms highlighted yellow; count shown; separate DOCX; original unchanged | NOT TESTED |
| UAT-09 | Ordlister and regler | list opens, validates and remains local | NOT TESTED |
| UAT-10 | Terminology/project workflow | import, filters, navigation and save work | NOT TESTED |
| UAT-11 | Languages | Danish, English, French, Swedish, Norwegian Bokmål and German labels/help are usable and not clipped | NOT TESTED |

These are acceptance tests, not evidence that the underlying automated tests are absent. Word/OnlyOffice, visual layout and a real manual close/cancel interaction remain open gates.

## Kort praktisk vejledning til Henrik

1. Hent og start den lokale [TEST.exe](../dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe). Brug kun lokale kopier af egne dokumenter; upload ingen kundedata.
2. Vælg et PDF/DOCX-eksempelpar og start kontrol. Kontroller, at status viser trin under arbejdet, og at 100 % først vises sammen med afsluttet status og klar resultatvisning. Notér PASS/FAIL og bemærkninger ved UAT-01/UAT-02.
3. Start en stor kontrol og tryk **Annullér**. Kontroller først `Annullerer` og derefter `Kontrol annulleret`. Kontroller, at ufuldstændige resultater ikke publiceres, og start derefter en ny kontrol. Udfyld UAT-03.
4. Gentag en stor kontrol og luk med X. Kontroller, at programmet lukker uden fejlmeddelelse eller hængende proces. Udfyld UAT-04.
5. Test PDF-tekstdiagnose, Word-markeringer/kommentarer og følsomme ord. Kontroller separat output og uændrede originaler. Udfyld UAT-05–UAT-08.
6. Åbn Ordlister og regler, Terminologi og Projektworkflow. Skift mellem dansk, engelsk, fransk, svensk, norsk bokmål og tysk og kontrollér knapper, status og hjælpetekster. Udfyld UAT-09–UAT-11.

For hvert punkt skrives `PASS`, `FAIL` eller `NOT TESTED` samt en kort bemærkning. Det er acceptresultaterne, ikke den automatiske testsuite, der afgør den manuelle gate.

### Translation lookup acceptance

| ID | Handling | Forventet resultat | Status |
|---|---|---|---|
| UAT-12 | Indlæs `ordliste.xlsx` og et DOCX | Matches vises, og mouseover efter kort forsinkelse viser kilde + oversættelser | NOT TESTED |
| UAT-13 | Klik på et match og flyt musen væk | Klik viser samme opslag; popup lukker uden flimmer | NOT TESTED |
| UAT-14 | Opret Word-kopi med kommentarer | Ny DOCX åbner i Word, kommentarer er synlige, originalen er uændret | NOT TESTED |
| UAT-15 | Test tekstbaseret PDF og 100/300/500 siders dokument | Viewer reagerer brugbart; image-only PDF giver ingen falsk matchstatus | NOT TESTED |
# UAT-16 | Hold musen over et markeret ord i mindst 30 sekunder | Popup forbliver synlig, kan rulles og lukker først kontrolleret efter musen forlader både fund og popup | NOT TESTED
# UAT-17 | Flyt hurtigt mellem to markerede ord | Tidligere popup lukkes, og det nye opslag vises uden flimmer eller stale tekst | NOT TESTED
# UAT-18 | Eksportér 175-siders kontrolresultat | Antal analyserede fund, kontrolmærker og kommentarer stemmer; Åbn Word åbner markeret output | NOT TESTED
# UAT-19 | Åbn markeret DOCX i Word | Nummererede farvede kontrolmærker og native kommentarer er synlige uden reparationsdialog | NOT TESTED
# UAT-20 | Kontrollér dokument med forskellig linje- og afsnitsinddeling | Automatisk PDF-linjeombrydning rapporteres ikke som høj-sikkerheds manglende tekst | NOT READY
# UAT-21 | Gennemgå strukturelle fund | Indholdsfund og strukturelle fund vises separat med alignment-sikkerhed | NOT READY
# E1-UAT | Structured extraction | Model preserves reader order and positions; no user-visible alignment behavior is claimed | NOT APPLICABLE UNTIL E.7
# E1-SUPP-UAT | Forskudte tekstgrænser | Identisk ordsekvens må senere kunne vises som strukturel forskel uden tekstfund | NOT READY UNTIL E.4
# E2-UAT | Sekventiel alignment | Alignment må bevare rækkefølge og vise usikkerhed uden at skabe Word-fund | NOT READY UNTIL E.7
# E3-UAT | Dokumenterede tekstfund | Identisk tekst og usikker alignment giver ingen Word-fund; konkrete tokenforskelle vises særskilt | NOT READY UNTIL E.7
# E4-UAT | Strukturel integritet | Identisk tekst med dokumenteret grænseforskel giver strukturfund og plan, men ændrer ikke originalen | NOT READY UNTIL E.7/E.9
# E7-UAT | Ny PDF–DOCX-motor i TEST.exe | Vælg tekstindhold/linjeskift, se separate tal og eksporter kun dokumenterede fund | BLOCKED PENDING POSITION RESOLVER
# E7.1-UAT | Resolverede DOCX-positioner | Markeringspositioner skal stemme med faktisk run og tekstkontekst | NOT READY UNTIL RUNTIME INTEGRATION
# E.9B GUI-accept

Kontrollér diagnose, Vælg alle/Fravælg alle, selektiv normalisering, tekstlighed og åbning af den separate normaliserede DOCX.
