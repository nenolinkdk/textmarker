# I.8B24A.1 benchmark

Miljø: Windows x64, Python 3.12.14, repository `.venv`, PyMuPDF/fitz og pypdf fra det installerede miljø, psutil 7.x. Målingen bruger `time.perf_counter()` omkring `diagnose_pdf()` og RSS før/efter processen via psutil; RSS er ikke en maksimal-allokeringsmåling. Første 10-siders måling indeholder import/warm-up og bør derfor ikke sammenlignes direkte med senere rækker.

| Sider | PDF-bytes | Samlet diagnose (ms) | RSS før | Peak RSS | RSS efter | Fund | Status |
|---:|---:|---:|---:|---:|---:|---|
| 10 | 5,900 | 381.75 | 2,174,976 | 72,171,520 | 72,171,520 | 20 | complete |
| 100 | 51,261 | 746.23 | 2,105,344 | 73,670,656 | 73,670,656 | 200 | complete |
| 300 | 152,547 | 1,166.99 | 2,154,496 | 76,390,400 | 76,390,400 | 600 | complete |
| 500 | 253,907 | 1,855.18 | 2,158,592 | 77,049,856 | 77,049,856 | 1,000 | complete |

Benchmarken kører hver diagnose i en separat child-process og sampler `psutil.Process(pid).memory_info().rss` under hele kørslen. Det inkluderer native bibliotekers proceshukommelse og er derfor egnet til peak-RSS, men ikke til detaljeret allocator attribution. RSS vokser moderat fra ca. 72.2 MB til 77.0 MB i dette syntetiske datasæt; resultaterne er en baseline, ikke en produktions-SLA.
