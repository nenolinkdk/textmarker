# I.8B24A.1 benchmark

Miljø: Windows x64, Python 3.12.14, repository `.venv`, PyMuPDF/fitz og pypdf fra det installerede miljø, psutil 7.x. Målingen bruger `time.perf_counter()` omkring `diagnose_pdf()` og RSS før/efter processen via psutil; RSS er ikke en maksimal-allokeringsmåling. Første 10-siders måling indeholder import/warm-up og bør derfor ikke sammenlignes direkte med senere rækker.

| Sider | PDF-bytes | Samlet diagnose (ms) | RSS før | RSS efter | Fund | Status |
|---:|---:|---:|---:|---:|---:|---|
| 10 | 5,900 | 5,560.43 | 31,117,312 | 68,009,984 | 20 | complete |
| 100 | 51,261 | 523.63 | 68,571,136 | 70,356,992 | 200 | complete |
| 300 | 152,547 | 1,923.72 | 72,032,256 | 71,135,232 | 600 | complete |
| 500 | 253,907 | 2,118.30 | 74,412,032 | 76,386,304 | 1,000 | complete |

Benchmarken viser ingen lineær RSS-vækst i disse målinger, men måler kun proces-RSS og ikke peak allocation. Afbrydelse er verificeret som callback-semantik i motoren, men der er ikke endnu en separat tidsmåling af maksimal afbrydelseslatens. Resultaterne er derfor egnet som baseline, ikke som produktions-SLA.
