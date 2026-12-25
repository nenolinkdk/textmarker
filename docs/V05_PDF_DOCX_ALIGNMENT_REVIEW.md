# I.8B24E – PDF–DOCX Alignment & Structural Integrity Review

Status: Technical analysis only — implementation of a revised alignment model is intentionally pending approval.

## Executive conclusion

The current checker does not perform structural PDF–DOCX alignment. It compares two flat, normalized segment sequences with `difflib.SequenceMatcher`:

- PDF segments are non-empty extracted text lines, with `location = PDF page number`.
- DOCX segments are non-empty body paragraphs followed by table-cell paragraphs, with `location = sequential paragraph number`.
- The analyzer compares normalized segment text and emits one finding per opcode block or selected replacement segment.

This design can identify broad text changes, but it cannot reliably distinguish automatic PDF line wrapping from a real missing paragraph/line break. It also assumes that sequence-level alignment is sufficient to choose a DOCX anchor. The manual result (12 apparent omissions, none real at the reviewed locations) is consistent with this limitation, but the supplied customer documents were not available in the repository, so the exact 175-page case cannot yet be reproduced.

## Existing pipeline and observed risks

1. `extract_pdf()` uses `page.get_text("text")`, splits on line endings and discards empty lines. Page identity is retained, but text-block, line-coordinate and visual-line information is discarded.
2. `extract_docx()` keeps non-empty paragraphs and table-cell paragraphs. Empty paragraphs and explicit manual line breaks are discarded; body and table locations share one sequential number space.
3. `normalize()` applies NFC, ligature expansion, whitespace collapse and a narrow hyphen/newline join. This is useful for text comparison, but the normalized representation no longer preserves whether a break was a PDF line wrap, a manual break or a paragraph boundary.
4. `analyze_documents()` compares only `p=[normalize(segment.text)]` and `d=[normalize(segment.text)]`. `SequenceMatcher` therefore aligns lines with paragraphs, not paragraphs with paragraphs or visual blocks with paragraphs.
5. A `delete` opcode is currently classified as `MISSING_TEXT` with high confidence. A `replace` opcode can also create high-confidence `MISSING_TEXT` findings when per-segment ratios fall below 0.55. That confidence is not empirically calibrated.
6. Finding anchors use the first segment in an opcode and the first DOCX segment in the corresponding block. This is not a verified character/run position.
7. Word export currently uses paragraph numbers and run text. It appends numbered marker runs and inserts comments on the first run of the selected paragraph. It does not carry a structural alignment span or a character offset from the analyzer.
8. There are no competing active PDF–DOCX analyzers found in the repository. The PDF silent-error engine is a separate diagnostic path and is not an alternative PDF–DOCX alignment engine. The run-aware DOCX marker engine and PDF–DOCX comment/export engine are separate concerns, but both consume the current paragraph locator model.

## Most likely failure causes

The failure is likely a combination of:

- segment granularity mismatch: PDF visual lines versus DOCX paragraphs;
- loss of structural metadata during extraction and normalization;
- `SequenceMatcher` opcode boundaries being treated as semantic omissions;
- high-confidence classification of uncertain replacements/deletions;
- paragraph-level anchoring without a stable character/run span.

It is not currently evidence of a Word marker-only defect. The exporter can transfer more than 1,000 findings, and the I.8B24D regression now validates marker and comment counts. However, if the analyzer supplies false or poorly anchored findings, the Word output will faithfully expose the wrong findings.

## Proposed model for approval

Implement a staged, monotonic alignment model:

1. Preserve raw text and structural metadata in extraction: PDF page, block, line, bounding box and raw line; DOCX body/table paragraph, run index, character span and explicit break markers.
2. Build comparison units at two levels: paragraph-like blocks for content alignment and visual lines only for structural analysis.
3. Use unique normalized anchors (long text windows) to establish ordered 1:1 regions. Within each region, support 1:N, N:1 and N:M grouping by adjacent units, with bounded dynamic programming rather than all-pairs scans.
4. Emit alignment confidence separately from content confidence. An uncertain alignment must never become high-confidence `MISSING_TEXT`.
5. Classify content and structure independently. Existing `MISSING_TEXT`, `EXTRA_TEXT`, `CHANGED_TEXT` and `REPEATED_TEXT` remain content findings. New structural categories are `MISSING_LINE_BREAK`, `EXTRA_LINE_BREAK`, `MERGED_PARAGRAPHS`, `SPLIT_PARAGRAPH`, `ALIGNMENT_UNCERTAIN` and `TYPOGRAPHIC_DIFFERENCE`.
6. Keep the original text, normalized text and structural spans in the result model. Word export should consume the verified DOCX paragraph/run span and place marker/comment at that span, or explicitly report `MANUAL_REVIEW` when no safe span exists.

### Alternatives considered

- Whole-document character-level Levenshtein: preserves text detail but loses page/paragraph semantics and is costly for novels.
- Pure paragraph-level `SequenceMatcher`: cheap, but cannot distinguish line breaks or 1:N/N:1 conversion changes.
- Coordinate-only PDF alignment: useful for visual lines, but cannot infer authorial paragraph structure from every PDF.
- External document-conversion or OCR pipeline: outside scope and would add dependencies/uncertainty.

The recommended staged model combines ordered anchors, adjacent grouping and explicit uncertainty. It does not claim that a PDF alone reveals the author's paragraph structure.

## Empirical quality gate

Before implementation is accepted, the fixture set must contain known truth labels for text and structure. Report separately:

- true positives, false positives, false negatives;
- precision, recall and F1 for content findings;
- precision, recall and F1 for structural findings;
- alignment accuracy for 1:1, 1:N, N:1 and N:M cases;
- marker-placement accuracy and comment-placement accuracy.

Parser confidence is not a substitute for these measurements. The current baseline is not a measured precision/recall score because the customer reference documents and verified labels are not present in the repository.

## Required synthetic regression set

The approved implementation should add anonymized fixtures for identical text with different paragraphing, missing/extra breaks, merged/split paragraphs, automatic line wrapping, repeated short phrases, shifted indexes, real omission/addition, ligatures, Unicode, dash variants and 175–500-page scaling. Each fixture needs expected category, alignment relation, confidence class and Word anchor.

## Acceptance gate and current decision

Current manual acceptance: **FAIL** for the reported novel case. Technical status: **PARTIAL / analysis complete, redesign not started**.

No customer documents were copied or uploaded. No OCR, parser replacement, merge, tag or release was performed. `DISTRIBUTION_LICENSE_PENDING` remains in force.

Approval requested before implementing the staged alignment model.
