# I.8B24C – Performance, cancellation and FSM consistency

## Finding

The apparent hang was in `pdf_docx_checker.analyzer.analyze_documents`, not PDF or DOCX extraction. For a large replacement block it calculated a `SequenceMatcher` ratio for every PDF segment against every DOCX segment. A 500-page synthetic book therefore spent about 20.6 seconds in comparison/classification while extraction took under 0.3 seconds.

For equal-sized replacement blocks larger than 32 segments, the existing replacement alignment is now used for the per-segment missing/changed check. This removes the quadratic nested scan without changing categories, thresholds or normalization rules. Smaller and unequal blocks retain the previous detailed matching path.

## Measured pipeline timings

Measured with `time.perf_counter()` around the existing pure functions on Windows/Python 3.12.14, using synthetic PDF/DOCX documents:

| Pages | PDF extract | DOCX extract | Compare/classify | Total |
|---:|---:|---:|---:|---:|
| 10 | 118.00 ms | 46.89 ms | 9.43 ms | 174.33 ms |
| 100 | 28.07 ms | 61.15 ms | 13.15 ms | 102.37 ms |
| 300 | 84.42 ms | 84.25 ms | 39.59 ms | 208.27 ms |
| 500 | 132.98 ms | 106.51 ms | 94.19 ms | 333.68 ms |

The first 10-page PDF extraction includes parser warm-up. The benchmark script is `tools/benchmark_pdf_docx_pipeline.py` (run separately; it creates only synthetic work files).

## GUI FSM / worker sequence

```text
IDLE -> RUNNING
RUNNING: Indlæser PDF -> Indlæser Word-dokument -> Sammenligner dokumenter
         -> Klargør resultater -> worker returns
worker returns -> QThread.finished -> publish result + 100% + enable actions
RUNNING -> CANCELLING -> QThread.finished -> CANCELLED
RUNNING -> FAILED only after QThread.finished
```

The GUI now stores worker output as pending data. It does not show “Kontrol gennemført” or 100% from the worker result signal. Those are published only from `thread.finished`, after the worker thread has stopped. Cancellation is cooperative: a parser/library call already in progress cannot be interrupted mid-call, but its result is discarded if cancellation was requested before publication. Closing with X requests cancellation and waits up to five seconds; no forced thread termination is used.

Known limitation: the current PDF/DOCX extraction libraries do not expose fine-grained cancellation inside one extraction call. Progress is therefore stage-based; it is not a byte-level progress estimate.

## Final stabilization build

Reproduced with `tools/benchmark_pdf_docx_pipeline.py` on Windows 11/Python 3.12.14. Current run: 10 pages **364.67 ms**, 100 pages **106.01 ms**, 300 pages **209.35 ms**, 500 pages **310.57 ms**. The first 10-page run includes warm-up; these figures are diagnostic, not release thresholds. The benchmark measures one PDF extraction, one DOCX extraction and one comparison/classification pass; no duplicate PDF extraction was observed in this path.

The final stabilization TEST.exe was built from source commit `6b8c8cf` with PyInstaller 6.11.1, PySide6/Shiboken6 6.7.3, pypdf 7.3.1 and Python 3.12.14. It started in a separate process and remained alive for five seconds. Manual cancellation, X-close, Word rendering and all-module click-through remain Henrik acceptance tests.
