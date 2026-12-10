# I.8B24B – GUI integration report

## Result

The PDF Silent Error Detection engine is available from the PDF/document-control module and as a standalone dialog. The dialog runs the existing engine in a worker thread, projects its authoritative states into status/progress controls, supports cancellation, side-based findings, detail excerpts, filtering, original-PDF opening and safe UTF-8-BOM CSV/escaped HTML export.

I.8B24C corrects the premature-completion race and removes the quadratic large-block comparison bottleneck. Result publication and 100% now occur only after `QThread.finished`; the 500-page synthetic pipeline decreased from approximately 20.84 seconds to 0.334 seconds without changing detection rules.

The existing PDF–DOCX comparison, marking, comments and reports were not rewritten. OCR is documented only and is not implemented.

## Verification

- Full suite: 177 passed, 0 failed, one existing fitz deprecation warning.
- Qt offscreen construction test passed.
- PDF–DOCX regression tests passed (including colored markers and native Word comments).
- TEST.exe built and remained alive for five seconds in a separate-process smoke test.
- Artifact: `dist-text-tools-0.5/Nenolink-Text-Tools-0.5-TEST.exe`
- Size: 72,239,814 bytes.
- SHA-256: `4FA929F5A3E976555738A114C915E52AE854E58F1FE4D902241AFECD50F2DEE0`.

Updated I.8B24C TEST build: 72,241,394 bytes, SHA-256 `B4890740C20805F67BD95093CDFB6F7375E09D4AEBE4961038F129A2846DB563`; startup smoke-test remained alive after five seconds.

## FSM and limitations

The worker uses the approved diagnosis engine state sequence and cancellation callback. UI controls are enabled/disabled from worker lifecycle/result state. A full interactive manual click-through of every locale was not performed in this environment. Translation fallback for the new dialog remains English for some secondary labels and is recorded as an open localization polish item. Commercial distribution remains blocked by `DISTRIBUTION_LICENSE_PENDING` for PyMuPDF.
