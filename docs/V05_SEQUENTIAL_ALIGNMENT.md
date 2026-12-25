# E.2 Sequential Alignment Engine

## Scope

E.2 provides ordered correspondence between E.1 PDF lines and DOCX paragraphs. It returns alignment results only. It does not classify missing/extra/changed text, create Word markers/comments, generate reports or modify the GUI.

## Algorithm

The engine creates deterministic unit fingerprints from the E.1 normalized representation and runs one ordered `SequenceMatcher` pass. Exact opcode blocks become 1:1 anchors. Non-equal local blocks are retained as 1:N, N:1 or N:M relations with token-overlap evidence. Insert/delete regions become unmatched PDF/DOCX passages. No global all-pairs paragraph ratio scan is used.

Complexity is the matcher complexity plus O(P + D) extraction of unit fingerprints; the engine does not add a quadratic per-segment comparison. The current local block strategy is intentionally conservative: it preserves uncertain relations instead of inventing text errors. Repeated fingerprints may produce a weak/uncertain local relation and alternatives are reserved for later anchor disambiguation.

## Result model

`AlignmentResult` contains a stable ID, relation type, PDF/DOCX positions, raw and normalized passages, token intervals, TextBoundary references, ordered anchor IDs, evidence, qualitative confidence (`exact`, `strong`, `weak`, `uncertain`) and alternatives. Confidence is not a probability and is not empirically calibrated.

`ALIGNMENT_UNCERTAIN`, unmatched passages and weak relations are not documented text findings and cannot authorize Word export under the Strict Finding Policy.

## FSM

`IDLE → INPUT_VALIDATED → ANCHORS_IDENTIFIED → SEQUENTIALLY_ALIGNED → LOCALLY_ALIGNED → RESULT_VALIDATED → READY`; cancellation enters `CANCELLING → CANCELLED`, and invalid input or failed validation enters `FAILED`.

## Limitations and next phases

E.2 does not yet infer structural break errors, calculate precision/recall, project findings or replace the legacy engine. E.3 must add text-integrity evidence before any finding can be considered documented. E.4 will classify structural boundaries separately.
