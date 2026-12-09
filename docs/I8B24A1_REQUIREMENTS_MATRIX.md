# I.8B24A.1 kravsporingsmatrix

| Kravområde | Status | Evidens |
|---|---|---|
| GUI-uafhængig diagnose | PASS | `src/textmarker/pdf_silent_errors` |
| Primær/sekundær parser | PASS | PyMuPDF + pypdf adapters |
| Stabil FSM og afbrydelse | PASS | `STATES`, `state_history`, cancellation callback |
| Rå og normaliseret tekst | PASS | `PageText.raw_text` / `normalized_text` |
| Stabile fund-ID'er | PASS | SHA-1 over kategori/side/evidens/udtræk |
| Alle fundkategorier | PARTIAL | Enum og centrale regler findes; missing-text/true reading-order kan ikke bevises generelt uden layout/reference |
| Syntetiske fixtures | PASS | 15 faktiske + 5 simulerede, `tests/fixtures/pdf_silent_errors/manifest.json` |
| Kendt referencetekst | PASS | Manifest og reproducerbar ReportLab-generator |
| CER/WER | PASS | `tools/pdf_quality_metrics.py`, `tests/fixtures/pdf_silent_errors/cer_wer.json` |
| 10/100/300/500 benchmark | PASS | `tests/fixtures/pdf_silent_errors/bench/benchmark.json` |
| Regressionstest | PASS | 175 passed, 1 upstream FutureWarning |
| Peak native memory | PASS | Child-process RSS sampling in benchmark script |
| Real corrupt/encrypted PDFs | PASS | `tests/fixtures/pdf_silent_errors/failures`, 5 regression tests |
| Licensafklaring | OPEN BLOCKER | PyMuPDF AGPL/commercial choice kræver produktgodkendelse |
| GUI/OCR/TEST.exe | NOT IN SCOPE | Bevidst ikke implementeret i I.8B24A.1 |

Fixtures er lokale og syntetiske. PDF13–PDF17 er metadata-only simulerede cases; de må ikke forveksles med test af beskadigede/krypterede filer eller injektion af parserfejl.
