# I.8B24A – PDF Silent Error Detection

## Scope and architecture

`textmarker.pdf_silent_errors` is a GUI-independent, local diagnostic engine. It does not replace the existing PDF–DOCX checker or mutate input files. The primary parser remains PyMuPDF; `pypdf` is the independent secondary parser. Both raw page text and conservative NFC/whitespace-normalized text are retained.

The authoritative state sequence is:

```text
IDLE -> VALIDATING -> PRIMARY_EXTRACTION -> SECONDARY_EXTRACTION
     -> COMPARING -> CLASSIFYING -> COMPLETE
```

Any parser or validation failure enters `FAILED`; a cancellation enters `CANCELLED`. The engine never converts a parser exception into a successful empty page.

## Parser and licensing decision

PyMuPDF is retained as the existing primary parser in this phase. Its upstream licensing is AGPL-3.0-or-later or a commercial license; this is a distribution risk for a closed commercial Windows application and must be resolved with a commercial license or replacement before release. PyMuPDF's bundled MuPDF code is therefore not treated as cleared for commercial redistribution by this change.

`pypdf` is selected as the secondary parser because it is pure Python, BSD-3-Clause licensed, comparatively small for PyInstaller, and has no native rendering dependency. `pdfplumber` (MIT, built on pdfminer.six) remains a possible later diagnostic parser but was not added because it adds another dependency without improving the minimum independent extraction path. `pdfminer.six` is MIT. License notices and the final PyInstaller dependency audit remain release obligations.

## Findings and normalization

Findings use stable category identifiers from `FindingCategory`. Parser disagreement is evidence for manual review, not an automatic document error. Empty pages are not automatically labeled OCR-required. Normalization removes only NFC-equivalent spelling, whitespace runs and soft line-break hyphenation for comparison; raw excerpts remain available so meaningful differences are not hidden.

The result model contains the file reference, parser names/versions, page counts, analyzed pages, disagreement and text-layer counts, category counts, page findings, elapsed time, status, errors and limitations. It is intentionally serializable later by CSV/JSON/HTML adapters.

## Test and performance plan

The engine accepts cancellation and progress callbacks for future GUI integration. Synthetic PDFs must cover clean text, ligatures, hyphenation, images, mixed pages, duplicate layers, empty pages, headers/footers, Unicode anomalies, corruption and encryption. A future benchmark should record wall time and peak memory for 10/100/300/500 pages; no benchmark claim is made until reproducible fixtures and an environment with both parsers installed are available.

Known limitations: parser disagreement can be missed when both parsers make the same mistake; layout and reading-order checks are conservative and currently represented through disagreement signals; no OCR or automatic correction is performed.

I.8B24A.1's detailed traceability matrix is in `docs/I8B24A1_REQUIREMENTS_MATRIX.md`; measured synthetic-document results are in `docs/I8B24A1_BENCHMARK.md`. I.8B24A.2 adds reproducible CER/WER output, native-inclusive child-process peak-RSS measurement and real malformed/encrypted PDF fixtures. Technical acceptance is separate from commercial distribution: `DISTRIBUTION_LICENSE_PENDING` remains open for PyMuPDF.

## Translation keys

Future GUI adapters should expose keys under `pdf_silent_errors.*` for all categories and states in Danish, English, French, Swedish, Norwegian Bokmål and German. The core deliberately contains stable English machine identifiers only.
