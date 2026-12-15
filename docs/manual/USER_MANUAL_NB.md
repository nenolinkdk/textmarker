# Nenolink Text Tools v0.5 – brukerhåndbok

Dette er en lokal håndbok for profesjonell oversettelsesrevisjon. Velg grensesnittspråk i Innstillinger; kilde- og målspråk er uavhengige valg og endrer ikke manuskriptet.

## Prosjekt og filformater

Opprett et prosjekt, velg arbeidsmappe og angi språkpar. Text Marker tar DOCX/TXT og ordlister i CSV, MD eller TXT og lager en ny markert DOCX. Translation Risk Scanner krever nøyaktig `expression,category,color,severity,explanation,suggestion,enabled`. Interference Scanner krever `rule_id,expression,language,category,severity,color,explanation,suggestion,enabled`. Canonical rule packs har elleve kolonner og skal ikke blandes med de eldre formatene.

Velg alltid en ny outputfil. Et funn er et kontrollsignal, ikke en bekreftet oversettelsesfeil; les kilde og måltekst i sammenheng før du endrer noe.

## Moduler og arbeidsresultat

Dashboard velger prosjekt og arbeidssteg. Project Workflow samler prosjekt, språk, rule packs og DOCX og lager sporbare rapporter. Text Marker søker etter bokstavelige uttrykk og markerer et separat DOCX. Translation Risk Scanner viser mulige falske venner og misvisende nordiske likheter fra syv-kolonne CSV. Language Interference Scanner bruker ni-kolonne regler og RED/ORANGE/YELLOW-markering; felles dansk/norsk/svensk ord kan være riktig. Word Index teller ord med valgfri dansk eller norsk stoppordliste og eksporterer CSV/TXT for terminologi- og interferensrevisjon.

File Inventory lagrer filstier og kan åpne eller gjenbruke filer, men er ingen sikkerhetskopi. Terminology lagrer konsepter, flere språk og termstatus i SQLite; kundedata mappes eksplisitt og dubbletter slås ikke automatisk sammen. Glossaries & Rules validerer og administrerer lokale rule packs. Prompt Library og Prompt Builder lager redigerbare lokale instruksjoner; ingen tekst sendes til en ekstern tjeneste. Settings lagrer UI-språk, språkpar og mapper. Help åpner de tilsvarende offline-prosedyrene.

## Praktiske tutorials

1. Norsk–dansk litterær revisjon: åpne Risk Scanner, velg norsk DOCX og `data/examples/risk_rules_no_da.csv`, angi output og start. Sammenlign markerte uttrykk med dansk måltekst; korriger bare når kontekst og regelbeløp støtter det.
2. Interferens: velg en ni-kolonne regelpakke, filtrer kategori, kjør og les occurrence-rapportens forklaring. Kandidat betyr ikke bekreftet feil.
3. Word Index: velg DOCX, velg `nb`, slå stoppord av/på og eksporter. Bruk høye frekvenser til termkontroll og let etter kildeformer.
4. Terminologi: opprett konsept, legg til dansk og norsk term, velg status, importer kundens CSV med kolonnemapping, vurder dubbletter og eksporter canonical CSV.
5. Text Marker: velg DOCX og en CSV/MD/TXT-liste, start og åpne den nye filen; originalen beholdes.
6. Regel-fil: kopier eksempelet, behold headeren, lagre UTF-8 og rett validation-feil før scanning.
7. Prompt Library/Builder: velg Terminologikonsistens, `nb`→`da`, skriv domene, rediger kriterier, se preview, lagre kopi og eksporter TXT. Det kjøres ingen AI-analyse.

## Feilsøking

Blandede eller ugyldige CSV-skjema avvises. Manglende input, eksisterende output og kansellering skal ikke gi ufullstendige publiserte filer. Åpne DOCX i Word for siste kontroll av reparasjonsvarsel og formatering. All behandling foregår lokalt.
Text Marker-farger: TXT kan bruke `uttrykk%farge`, og CSV bruker kolonnen `color`. Uten farge brukes `yellow`. Bruk `%%` for et bokstavelig prosenttegn.
## Terminologi

Åpne Terminologi, klikk **Last inn eksempeltermer**, kontroller fem poster, velg et konsept, rediger eller legg til termer, importer eventuelt din egen CSV og eksporter. Last inn eksempeltermer bruker den medfølgende CSV-filen direkte; Importer CSV gjelder en ekstern fil med forhåndsvisning og kolonnemapping. De ti canonical-kolonnene er `concept_id`, `term_id`, `language`, `term`, `definition`, `subject_field`, `source_reference`, `approval_status`, `client_id` og `project_id`.
## Ordlister og regler

En regel er et kontrollerbart uttrykk; en regelpakke samler regler for et språkpar eller formål. Klikk **Last inn eksempelregler** for fem demonstrasjonsregler uten fildialog, eller bruk **Importer CSV** for egne filer. Velg regler for detaljer, aktiver/deaktiver dem og knytt valgte pakker til en prosjektprofil. Tilknytningen starter ikke skanning. Formatene for Translation Risk, Language Interference, canonical rule-pack og glossary er forskjellige.
Et konsept samler den felles betydningen; en term er en konkret betegnelse; en oversettelse er termen på et annet språk; et synonym er en alternativ term på samme språk. Eksempel: konseptet «hilsen» har `Hello` på engelsk og `Hej` på dansk.
## PDF–DOCX-kontroll

Velg PDF–DOCX-kontroll i hovednavigasjonen. Velg original-PDF og konvertert DOCX, eller klikk **Last inn eksempelpar**. Gå gjennom funnene og opprett ved behov en separat kontrollkopi med **Opprett markert DOCX**. Merkene er korte og fargede: magenta manglende tekst, blå endret tekst, oransje ekstra tekst og lilla gjentatt tekst. Velg Word-kommentarer: **Alle funn**, **Bare viktige funn** eller **Ingen**. Kommentarer opprettes bare ved sikre ankere; usikre funn krever manuell kontroll. Eksporter CSV eller HTML. Originalfilene endres aldri.
# PDF-tekstd diagnose (I.8B24B)

Velg en PDF og start diagnosen. Programmet sammenligner PyMuPDF og pypdf, viser funn per side og eksporterer CSV/HTML. Funnene er advarsler og ikke nødvendigvis feil. Bruk manuell kontroll eller OCR ved behov.

## Følsomme ord og uttrykk

I Tekstmarkering klikker du på **Marker følsomme ord og uttrykk**. Den danske listen markerer mulige treff med gul bakgrunn og lagrer en separat DOCX. Treff er språklige advarsler som må vurderes i sammenheng; teksten endres aldri automatisk.
# Oversettelsesordliste

Åpne modulen mellom Terminologi og Ordlister og regler. Last inn en lokal Excel-ordliste og et dokument. Direkte treff vises først; relaterte uttrykk kan slås av. Klikk eller hold musen over et treff for å se oversettelser. En separat Word-kopi kan få kommentarer uten at originalen endres.
