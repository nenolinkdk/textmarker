# PDF–DOCX Quality Checker v0.1

Modulet sammenligner en PDF med en PDF24-konverteret DOCX uden at ændre kilder eller terminologidatabase. PDF’en er reference (fil A), og DOCX’en er den konverterede version (fil B).

Brug knappen **PDF–DOCX-kontrol** i launcherens hovedlinje. Knappen **Indlæs eksempelpar** vælger det bundtede danske eksempelpar uden filvælger og starter kontrollen automatisk. Eksempelparret ligger i `data/pdf_docx_examples/`; `manifest.json` beskriver de forventede fund.

Vælg begge filer, klik **Start kontrol**, og gennemgå fund efter kategori: manglende, ekstra, gentaget eller ændret tekst samt mulige konverteringsproblemer. PDF-side og DOCX-afsnit vises sammen med originaluddrag og en sikkerhedsvurdering. Et PDF-dokument uden brugbart tekstlag afvises tydeligt; OCR er ikke en del af v0.1.

Rapporter kan eksporteres til CSV (UTF-8 med BOM) eller en lokal, HTML-escapet HTML-rapport. Eksport overskriver ikke automatisk eksisterende filer. Modulet bruger PyMuPDF til PDF-tekst og python-docx til DOCX-afsnit og tabeller; analysearbejdet kører i en worker, så vinduet ikke fryser.

## Testgrundlag

Analysemodellen har deterministiske fund-ID’er, konservativ Unicode-/ligaturnormalisering og status `Ny`. Word-kommentarer er ikke implementeret i I.8A.

### Word-kompatibel markering

Markeringer bruger OOXML `w:shd` med `w:fill` i stedet for hex-værdier i `w:highlight`. Word accepterer kun navngivne farver i `w:highlight`; den tidligere brug af hex dér kunne udløse reparationsadvarsel. Manglende PDF-tekst indsættes aldrig som ny brødtekst og vises som manuel kontrol, hvis der ikke findes et sikkert Word-anker.

Ved en sikker udeladelse markeres den første sikre DOCX-passage efter udeladelsen med pink `w:shd` (`FF99CC`). Pink betyder et kontrolanker — ikke at den pink tekst selv mangler. Word-kommentarer genereres ikke, når de ikke kan valideres sikkert.

Når kommentarmodulet kan validere OOXML sikkert, får det pink kontrolanker en ægte Word-kommentar med PDF-side og den uændrede manglende PDF-tekst. Kommentarstatus vises separat fra farvemarkeringen. `EXTRA_TEXT` markeres med gul `w:shd` (`FFF2CC`) på den mest specifikke ekstra passage, og får en selvstændig Word-kommentar. Ved overlap bevares øvrige fund; hvis et sikkert anker ikke kan verificeres, rapporteres `MANUAL_REVIEW`.

Eksempelparrets manifest indeholder to udeladelser på forskellige PDF-sider: ventesalsteksten på side 1 og overskriften “Afrejsen” på side 3. Hver sikker udeladelse får sit eget pink anker og sin egen Word-kommentar.

## Markeret dokument og sammenligning

Efter en analyse kan **Opret markeret DOCX** gemme en ny kopi med Word-kompatible `w:shd`-farver (`w:val="clear"` og eksplicit `w:fill`): pink for kontrolanker, orange for ændret, gul for ekstra og lilla for gentaget tekst. Word-kommentarer indsættes omkring eksisterende runs og ændrer ikke deres formatering. Ved overlap vælges én synlig farve deterministisk, mens øvrige fund bevares i resultatlisten/rapporten. Original-DOCX’en overskrives ikke; manglende tekst markeres ikke som om den fandtes i dokumentet.

**Sammenlign dokumenter** åbner et separat vindue med en faktisk PDF-side i venstre panel og en tydeligt tekstbaseret DOCX-visning i højre panel. PDF-side, DOCX-afsnit, zoom og funduddrag vises separat, fordi Word-layout og PDF-sider ikke nødvendigvis svarer én-til-én. Usikre placeringer skal kontrolleres manuelt.
