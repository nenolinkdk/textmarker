# v0.5 development roadmap

## Completed or technically implemented

- I.8B23: documentation and workflow stabilization.
- I.8B24A/.1/.2: PDF silent-error detection, verification, CER/WER, memory benchmarks and parser fixtures.
- I.8B24B: GUI integration and reports.
- I.8B24C: performance, cooperative cancellation and FSM/progress consistency.
- I.8B26C: Danish sensitive-language marking and regression coverage.

## Open or planned

- Manual Windows GUI, Microsoft Word/OnlyOffice and six-language click-through acceptance.
- I.8B25 OCR remains planned and is not implemented.
- Commercial distribution remains blocked by `DISTRIBUTION_LICENSE_PENDING` for PyMuPDF.
- No merge, tag or release is part of this checkpoint.

## I.8R test-plan revision

Test governance is now centralized in `MASTER_TEST_PLAN_V05.md`, `FSM_TEST_PLAN_V05.md`, `V05_REQUIREMENTS_TRACEABILITY.md` and `UAT_PLAN_V05.md`. OCR and later I.9 work remain planned and unimplemented.

Translation lookup is implemented locally with click/mouseover fallback and separate native Word-comment copies. Direct Word/Acrobat hover integration remains outside the public host APIs and no further runtime work is planned until Henrik completes manual acceptance.
# I.8B24E alignment revision

The manual PDF–DOCX acceptance failure is documented in `V05_PDF_DOCX_ALIGNMENT_REVIEW.md`. A staged structural alignment model is proposed, but no implementation starts until Henrik approves the model and supplies/authorizes an anonymized reference fixture.
# E.1 Structured Document Model

Implemented as a separate model/extraction boundary. E.2 sequential alignment is pending approval and is not included in the active comparison engine.
# E.2 Sequential Alignment

Implemented as an isolated engine over the E.1 model. The legacy comparison engine remains active; E.3 text-integrity evidence is required before projection or export.
# E.3 Text Integrity Analysis

Implemented as an isolated evidence gate over E.2 alignments. Structural analysis (E.4), result projection and GUI integration remain pending.
# E.9 Controlled Structural Correction

Reserved for preview, approval workflow, separate corrected DOCX, change log, post-correction verification and source preservation. E.4 generates plans only.
# E.5–E.7 runtime gate

E.5 projection and E.6 synthetic evaluation are implemented. E.7 remains gated until stable structured positions can be resolved to legacy DOCX run anchors without mixing old and new findings.
# E.9 – Controlled Paragraph Formatting Normalization

Planlagt efter afslutning af E.7. Funktionen skal kunne normalisere relevante
direkte Word-afsnitseegenskaber i en separat dokumentkopi efter et eksplicit
valg, uden at ændre tekst, tegnformatering eller typografitilknytning. Alle
ændringer skal valideres og registreres i en ændringslog. Ingen implementering
indgår i E.7 eller denne revision.

## E.9-afgrænsning efter UAT-observation

E.9 skal først skelne mellem faktiske tekstgrænser og layout, som Word selv
beregner. En kort linje uden `w:br`, `w:cr` eller afsnitsgrænse må ikke
klassificeres som et manglende linjeskift. Før en strukturel afvigelse kan
foreslås, skal analysen undersøge:

- venstre-/højreindrykning og førstelinjeindrykning;
- effektiv tekstbredde, direkte og nedarvet afsnitsformattering;
- `w:pPr`, `w:pStyle`, `w:spacing`, `w:tabs` og `w:jc`;
- sektionsspecifikke margener, spalter og sektionsskift;
- tekstbokse, rammer og andre layoutcontainere.

Formateringsbetingede layoutproblemer registreres separat fra dokumenterede
tekstgrænser. En senere normalisering skal efterligne relevante dele af
Ctrl+Q-princippet i en separat kopi, bevare tegnformatering og typografitilknytning
og skrive alle ændringer til en ændringslog. E.9 må ikke fjerne egenskaber
ukritisk.

# E.9B

GUI-diagnose og kontrolleret fjernelse af direkte højreindrykning er leveret. Fysisk strukturrettelse og E.9C er ikke omfattet.
