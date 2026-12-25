# I.8B24E.4 Structural Parser and Transformation Engine

## Scope

E.4 compares text boundaries independently of text content and generates a non-mutating correction plan. It does not modify DOCX files, integrate with the GUI or create Word markers.

The representation is `D = (T, B)`, where `T` is the aligned text sequence and `B` is the ordered set of documented boundaries. Visual PDF line wrapping is excluded from structural findings unless a later reference explicitly identifies it as a semantic boundary.

## Findings and operations

Structural candidates are `MISSING_LINE_BREAK`, `EXTRA_LINE_BREAK`, `MISPLACED_LINE_BREAK`, `MERGED_PARAGRAPHS`, `SPLIT_PARAGRAPH` and `MISPLACED_PARAGRAPH_BREAK`. Paragraph spacing remains a later secondary property.

All future corrections use one operation model: `INSERT_BOUNDARY`, `DELETE_BOUNDARY`, `MOVE_BOUNDARY`, `CHANGE_BOUNDARY_TYPE` and `CHANGE_SPACING`. E.4 emits `TransformationOperation` records with stable IDs, finding IDs, positions, evidence, preconditions, expected result and reversible status. `CorrectionPlan` validation is independent of document writing.

## Strict policy

Only identical aligned text with documented boundary evidence can become a structural finding. Uncertain alignment, ambiguous PDF structure and ordinary automatic line wrapping are diagnostic-only. Structural findings are never text findings.

## FSM

`VALIDATING → STRUCTURALLY_COMPARING → CLASSIFYING → PLAN_GENERATING → PLAN_VALIDATING → READY`; cancellation is `CANCELLING → CANCELLED`; parser and validation errors enter `FAILED`.

## E.9 roadmap

`E.9 Controlled Structural Correction` is reserved for preview, individual/all approval, separate corrected DOCX output, change log, post-correction verification and source preservation. Physical correction is not part of E.4.
