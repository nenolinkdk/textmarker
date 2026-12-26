# v0.5 Requirements Traceability Matrix

| Requirement ID | Module | FSM state/transition | Implementation reference | Test ID/group | Type | Status | Evidence |
|---|---|---|---|---|---|---|---|
| I8-B24A | PDF silent errors | diagnose → complete/failed | `src/textmarker/pdf_silent_errors` | `test_pdf_silent_errors.py` | Automated | PASS | fixtures, CER/WER, parser failures |
| I8-B24B | PDF text diagnosis GUI | idle → running → finished/cancelled | `pdf_silent_error_window.py` | `test_pdf_docx_checker.py` | Automated | PASS | GUI worker/report tests |
| I8-B24C | PDF–DOCX performance/FSM | running → thread.finished | `pdf_docx_quality_window.py`, analyzer | I.8B24C tests/benchmark | Automated + performance | PASS | 10/100/300/500 benchmark, cancellation tests |
| I8-B26C | Sensitive language | idle → processing → output | `main_window.py`, `sensitive_words_da.csv` | `test_sensitive_language.py` | Automated | PASS | 3 regression tests; manual Word open pending |
| I8-CORE | Matching/normalization | input → match → output | `matching`, `docx/highlighter` | `test_matching.py`, `test_docx_integration.py` | Automated | PASS | output integrity assertions |
| I8-UI | Six-language UI | locale switch | `ui_texts.py`, manuals | phase I.4/I.7 tests | Automated + manual | PARTIAL | key coverage automated; visual truncation pending |
| I8-FSM | State/worker consistency | all legal/illegal transitions | FSM sources and I.8B24C doc | `test_fsm.py` and phase tests | Automated + manual | PARTIAL | transition tests pass; X-close visual test pending |
| I8-SEC | Local/privacy/integrity | failure/cancel → cleanup | file writers and reports | risk/DOCX/PDF tests | Automated | PARTIAL | escaping/integrity covered; network audit/manual confidential-data test pending |
| I8-BUILD | Windows package | source commit → frozen startup | `build_v05.ps1` | build smoke procedure | Build | PASS | latest TEST.exe documented |
| I8-LIC | Distribution licensing | release gate | PyMuPDF dependency | license review | Manual/business | BLOCKED | `DISTRIBUTION_LICENSE_PENDING` |
| I8-B25A/B | OCR | planned | not implemented | planned | Not tested | PLANNED | no OCR implementation |
| I8-B26A/B | English/sensitive variants | planned | not implemented | planned | Not tested | PLANNED | no implementation |
| I8-B27/I9 | Product maturity and interchange | planned | not implemented | planned | Not tested | PLANNED | no implementation |

## I.8B24C final evidence

The current build evidence is the TEST.exe built from `6b8c8cf`: 72,243,994 bytes, SHA-256 `2A290986A680A7C84ACDB46E71DCA41375C8D65511C9C83C4F54A4E4BF422EA3`. Automated suite: 180 passed. Package startup smoke-test: PASS. Packaged functional analysis, cancellation, X-close and restart remain manual UAT items and are not promoted to PASS here.

| I8-LOOKUP | Translation lookup | lookup idle → dictionary/document loaded → popup/comment copy | `translation_lookup.py`, `translation_comments.py`, `translation_lookup_window.py` | `test_translation_lookup.py` | Automated + manual | PARTIAL | 3 automated tests; Word visual comments and packaged click-through pending |
# I8B28B.1 | Stable hover popup | delayed open, persistent hover, delayed close, replacement and scrollable popup | `translation_lookup_window.py` | `test_translation_lookup.py` | Automated + manual | PARTIAL | Timer and lifecycle regression tests pass; packaged mouseover acceptance pending
# I8B24D | PDF–DOCX marking regression | all accepted findings transferred to numbered markers/comments; output package validated | `pdf_docx_checker/marking.py`, `comments.py` | `test_pdf_docx_checker.py` | Automated + manual | PARTIAL | 10/100/1,000/2,000 synthetic exports automated; Word visual acceptance pending
# I8B24E | Alignment and structural integrity | preserve raw/normalized/structural representations; classify content separately from structure; verify marker placement | `docs/V05_PDF_DOCX_ALIGNMENT_REVIEW.md` | Future regression suite | Manual + future automated | PARTIAL / FAIL manual acceptance | Analysis complete; implementation awaits model approval
# E1 | Structured Document Model | raw/normalized/structural representations, traceability, reconstruction and validation | `structured_document.py` | `test_structured_document.py` | Automated | PASS for E.1 scope | Alignment and GUI excluded
# E1-SUPP | Independent text boundaries | represent visual/manual/paragraph/page/block boundaries with raw, normalized and token positions | `structured_document.py` | `test_structured_document.py` | Automated | PASS for E.1 | E.4 classification deferred
# E2 | Sequential alignment | ordered 1:1/1:N/N:1/N:M and unmatched/uncertain result model without classification/export | `sequential_alignment.py` | `test_sequential_alignment.py` | Automated | PASS for E.2 scoped engine | Precision/recall and empirical scale gate pending
# E2.1 | Alignment quality gate | reference relation metrics, positions, uncertainty and synthetic quality fixtures | `alignment_quality.py` | `test_alignment_quality.py` | Automated | PASS for fixture gate | Customer chapter unavailable; scale measurements diagnostic
# E3 | Text integrity | strict evidence-based MISSING/EXTRA/CHANGED analysis separate from alignment and export | `text_integrity.py` | `test_text_integrity.py` | Automated | PASS for scoped component | DUPLICATE and structural categories deferred
# E4 | Structural integrity and correction plan | boundary-only findings and validated non-mutating transformation plans | `structural_integrity.py` | `test_structural_integrity.py` | Automated | PASS for scoped E.4 | Physical correction deferred to E.9
# E5 | Finding projection | strict documented text/structural projection and green structural metadata | `projection.py` | `test_projection.py` | Automated | PASS adapter scope | Legacy GUI/export anchor resolver pending
# E6 | Comparative quality | actual synthetic PDF/DOCX evaluation and strict false-positive suppression | `test_e6_comparative.py` | `test_e6_comparative.py` | Automated | PASS synthetic scope | Customer chapter unavailable
# E7 | Runtime integration | active new motor in PDF–DOCX GUI and packaged functional acceptance | pending | pending | Manual + automated | BLOCKED | Stable structural IDs are not yet safely mapped to legacy DOCX run anchors
# E7.1 | DOCX position resolver | verified paragraph/run/character/XML mapping with fail-closed validation | `position_resolver.py` | `test_position_resolver.py` | Automated | PASS resolver gate | Runtime GUI/export activation pending
# E7.2 | Export adapter | resolver-approved projection to separate DOCX with fail-closed diagnostics | `export_adapter.py` | `test_export_adapter.py` | Automated | PARTIAL | Exact run/character placement and native structural comments pending
