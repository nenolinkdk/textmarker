# Changelog

## v0.5 – I.8 checkpoint

- Added PDF silent-error diagnosis, reports, parser-error fixtures, CER/WER and native-inclusive memory tooling.
- Integrated GUI diagnosis with cooperative cancellation and corrected worker/FSM completion.
- Added pipeline benchmarking and the Danish sensitive-language marker using separate DOCX output.
- Full automated regression suite: 180 passed.

- Added the translation lookup module: local `.xlsx` Source/Translation loading and click-to-translate DOCX/PDF viewing. Duplicate source rows are combined without losing distinct translations.
- Added separate DOCX output with native Word translation comments; the original DOCX remains unchanged.

Commercial distribution remains blocked by `DISTRIBUTION_LICENSE_PENDING` for PyMuPDF. No release, tag or merge is implied.

## I.8R – test-plan revision

- Added a master test plan, FSM test plan, requirements traceability matrix and manual user-acceptance plan.
- Recorded automated, performance, build, CI, manual and licensing gates separately.
- Recorded planned OCR/interchange work as planned/not tested; no OCR implementation was started.
