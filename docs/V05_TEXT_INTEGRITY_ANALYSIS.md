# E.3 Text Integrity Analysis

## Scope

E.3 consumes E.2 alignments and emits documented text findings only when a corresponding, sufficiently strong alignment contains a concrete token difference. It does not change alignment, structural categories or Word output.

`MISSING_TEXT`, `EXTRA_TEXT` and `CHANGED_TEXT` are produced from token-level opcodes inside a corresponding alignment. `DUPLICATE_TEXT` remains reserved for a later explicit duplicate-evidence rule; an unmatched passage is not automatically a duplicate or omission.

Unmatched, weak and uncertain alignments become `TextIntegrityDiagnostic` records only. They cannot create user-facing findings or authorize Word markers. Identical normalized token sequences create no finding, including ligature-equivalent text.

Each finding stores a stable ID, category, alignment ID, PDF/DOCX unit positions, text excerpts, context fields, concrete token evidence, rationale, qualitative `documented` status and later-export position references. No probability is claimed.

## FSM

`ALIGNMENT_READY → TOKENIZING → COMPARING → EVIDENCE_VALIDATING → FINDINGS_READY`; weak/uncertain evidence goes to `DIAGNOSTIC_ONLY`, cancellation to `CANCELLING → CANCELLED`, and errors to `FAILED`.

## Strict policy

An unmatched line, different paragraph number, line wrapping difference or high internal score is insufficient. A missing passage requires corresponding anchors and concrete token evidence. Structural boundary errors remain E.4 work. The local customer chapter was not available, so the expected zero-false-positive result for the 12 reviewed locations is documented but not independently measured here.
