# PDF–DOCX Quality Checker v0.1

Modulet sammenligner en PDF med en PDF24-konverteret DOCX uden at ændre kilder eller terminologidatabase. PDF’en er reference (fil A), og DOCX’en er den konverterede version (fil B).

Brug knappen **PDF–DOCX-kontrol** i launcherens hovedlinje. Knappen **Indlæs eksempelpar** vælger det bundtede danske eksempelpar uden filvælger og starter kontrollen automatisk. Eksempelparret ligger i `data/pdf_docx_examples/`; `manifest.json` beskriver de forventede fund.

Vælg begge filer, klik **Start kontrol**, og gennemgå fund efter kategori: manglende, ekstra, gentaget eller ændret tekst samt mulige konverteringsproblemer. PDF-side og DOCX-afsnit vises sammen med originaluddrag og en sikkerhedsvurdering. Et PDF-dokument uden brugbart tekstlag afvises tydeligt; OCR er ikke en del af v0.1.

Rapporter kan eksporteres til CSV (UTF-8 med BOM) eller en lokal, HTML-escapet HTML-rapport. Eksport overskriver ikke automatisk eksisterende filer. Modulet bruger PyMuPDF til PDF-tekst og python-docx til DOCX-afsnit og tabeller; analysearbejdet kører i en worker, så vinduet ikke fryser.

## Testgrundlag

Analysemodellen har deterministiske fund-ID’er, konservativ Unicode-/ligaturnormalisering og status `Ny`. Word-kommentarer er ikke implementeret i I.8A.
