# v0.5 FSM Test Plan

The authoritative FSM sources are `src/textmarker/application/fsm.py`, the PDF silent-error state definitions and the worker lifecycle documented in `docs/I8B24C_PERFORMANCE_FSM.md`. Code coverage alone does not establish FSM verification.

| FSM area | Required coverage | Evidence/status |
|---|---|---|
| Application FSM | start, back, reset, edit, save and invalid guards | `test_fsm.py`; automated PASS |
| PDF/DOCX worker | IDLE → RUNNING → finished/FAILED/CANCELLED | `test_pdf_docx_checker.py`; automated PASS |
| PDF silent-error diagnosis | extraction, comparison, classification, complete, failed, cancelled | `test_pdf_silent_errors.py`; automated PASS |
| Progress projection | stage labels, monotonic progress, 100% only after worker finished | I.8B24C tests/docs; automated PASS |
| Delayed signals | result not published before `QThread.finished` | I.8B24C regression coverage; automated PASS |
| Restart | new run after cancellation or failure | automated coverage present for worker paths; GUI click-through NOT TESTED |
| Close during work | X requests cooperative cancellation and waits | implementation documented; manual Windows acceptance NOT TESTED |
| Buttons/results | enablement follows authoritative state; no partial result publication | automated model/GUI coverage; full visual acceptance NOT TESTED |

Required negative cases are illegal transitions, duplicate completion/error signals, cancellation during extraction, parser failure, and stale result publication. Any future FSM change must add a transition test and update this table.

## Final I.8B24C verification

Automated regression evidence confirms the worker-result publication path, cancellation result suppression and progress completion behavior. The remaining GUI-only cases—pressing Cancel during a real long run, closing with X, and starting a second run after cancellation—are explicitly **NOT TESTED** in the packaged application and require manual acceptance.

## Translation lookup projection

`LOOKUP_IDLE → DICTIONARY_LOADED → DOCUMENT_LOADED → MATCHES_VISIBLE → POPUP_VISIBLE` is the module-level UI projection. Mouseleave returns to `MATCHES_VISIBLE`; closing the window returns to `LOOKUP_IDLE`. Word-comment export is a separate `DOCUMENT_LOADED → COMMENT_COPY_WRITTEN` action and never mutates the source. Automated tests cover the deterministic actions; hover timing, popup placement and Word balloon/card presentation are manual acceptance items.
# I.8B28B.1 hover-popup FSM

The hover projection uses `HOVER_WAIT` (350 ms), `HOVER_VISIBLE` and `HOVER_CLOSE_WAIT` (500 ms). Entering the marker or popup cancels the close timer; leaving both closes the non-modal popup after the delay. A new marker closes the prior popup before opening the replacement. The click dialog remains modal and unchanged.
# I.8B24D PDF–DOCX export verification

The export projection is `ANALYZED → EXPORTING → OUTPUT_VALIDATED → PUBLISHED`. Every accepted finding receives a numbered `marker-id`; native Word comments are verified in the generated package before the GUI reports success. Findings without a safe paragraph anchor remain `MANUAL_REVIEW` and are counted explicitly.
# I.8B24E alignment FSM proposal

The proposed future projection is `INPUTS_READY → STRUCTURE_EXTRACTED → ANCHORS_BUILT → SEGMENTS_ALIGNED → CONTENT_CLASSIFIED → STRUCTURE_CLASSIFIED → OUTPUT_READY`. `ALIGNMENT_UNCERTAIN` is a valid result state and must not be projected as high-confidence missing text. This phase documents the model only; implementation awaits approval.
# E.1 document extraction FSM

`IDLE → LOADING → EXTRACTING → NORMALIZING → VALIDATING → READY`; cancellation may enter `CANCELLING → CANCELLED`, while parser or validation errors enter `FAILED`. E.1 exposes model-level transitions only; GUI projection remains unchanged.
# E.2 sequential alignment FSM

Authoritative projection: `INPUT_VALIDATED → ANCHORS_IDENTIFIED → SEQUENTIALLY_ALIGNED → LOCALLY_ALIGNED → RESULT_VALIDATED → READY`; `CANCELLING → CANCELLED` and validation/parser failures → `FAILED`. E.2 emits alignments only and cannot publish Word findings.
# E.3 text integrity FSM

`ALIGNMENT_READY → TOKENIZING → COMPARING → EVIDENCE_VALIDATING → FINDINGS_READY`; weak/uncertain alignment enters `DIAGNOSTIC_ONLY`, cancellation enters `CANCELLING → CANCELLED`, and failures enter `FAILED`. Only evidence-validated findings can proceed to a future projection phase.
# E.4 structural integrity FSM

`VALIDATING → STRUCTURALLY_COMPARING → CLASSIFYING → PLAN_GENERATING → PLAN_VALIDATING → READY`; `CANCELLING → CANCELLED`; errors → `FAILED`. Visual-only PDF lines and uncertain alignments terminate in diagnostics, not user findings.
# E.5–E.7 projection gate

`DOCUMENTED_FINDINGS_READY → POSITION_RESOLUTION → PROJECTION_VALIDATED → EXPORT_READY`; missing/ambiguous structural-ID resolution enters `DIAGNOSTIC_ONLY` and cannot reach export. E.7 GUI integration remains gated until the resolver maps stable model positions to verified DOCX run anchors.
# E.7.1 resolver FSM

`UNRESOLVED → RESOLVING → VALIDATING → RESOLVED`; identity, raw-text or context mismatch → `REJECTED`; unexpected exception → `FAILED`. Only `RESOLVED` positions may reach a future Word projection adapter.
