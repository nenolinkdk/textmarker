# E.1 Structured Document Model

## Scope

E.1 defines document extraction data structures only. It does not align documents, classify findings, change GUI behavior or replace the active comparison engine.

## Interfaces

`extract_structured_pdf(path) -> StructuredDocument` preserves page, block and visual-line order, raw text, normalized text, bounding boxes and available PyMuPDF span metadata.

`extract_structured_docx(path) -> StructuredDocument` preserves body/table paragraph order, runs, raw run text, normalized run text, character offsets, manual line/page breaks, tabs, basic run typography and stable XML paths.

`normalize_trace(raw) -> NormalizedText` returns raw text, normalized text, normalized-character-to-raw-character offsets and named transformations. Ligature expansion and whitespace collapsing are traceable; the raw text is never replaced.

`reconstruct_raw(document)` reconstructs the extracted text in reader order. `validate_document(document)` reports duplicate IDs, missing identity and run reconstruction errors. Validation does not prove parser completeness or semantic paragraph structure.

## Data model

PDF hierarchy: `StructuredDocument → PdfPage → PdfTextBlock → PdfLine → NormalizedText`.

DOCX hierarchy: `StructuredDocument → DocxParagraph → DocxRun → NormalizedText`.

PDF line breaks are observed visual layout. They are not interpreted as semantic paragraph breaks. DOCX manual breaks are represented separately from paragraph boundaries.

## Determinism and limitations

IDs are derived from reader-order positions and are deterministic for the same source. The model keeps extracted span dictionaries for later font/position analysis. It does not infer authorial structure, perform alignment, use OCR or inspect headers/footers/footnotes/text boxes beyond the current extraction scope.

## Test requirements

E.1 tests cover Unicode, ligatures, whitespace, tabs, manual line breaks, multiple runs, reconstruction, stable IDs and validation. Later phases must add PDF fixtures, page/block geometry, 10/100/175/300/500-page performance, and alignment relations.

## Text-boundary supplement

`TextBoundary` represents a boundary independently of word identity. It stores boundary kind, raw and normalized character offsets, token index, observed/inferred flags and optional geometric gap. E.1 distinguishes observed visual lines, manual line breaks, paragraph boundaries, pages and blocks. It does not infer semantic paragraph structure.

E.4 candidates recorded for later classification are `MISPLACED_LINE_BREAK`, `MISPLACED_PARAGRAPH_BREAK` and `PARAGRAPH_SPACING_DIFFERENCE`. A missing break paired with a nearby extra break may later be grouped as one misplaced boundary when the word sequence is identical; E.4 must not classify that case as missing or changed text.
