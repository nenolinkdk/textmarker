# Nenolink TextMarker

A local, offline Windows application for highlighting specified words and phrases in a Microsoft Word document using a user-supplied word list.

**Status:** v0.5 implementation checkpoint. Automated tests pass; manual acceptance and commercial licensing remain open.

## User workflow

1. Select a source `.docx` or UTF-8 `.txt` manuscript.
2. Select a `.csv`, `.txt`, or `.md` list of terms and expressions.
3. Review/edit matching options and category colors.
4. Start processing and review the results.
5. Save a new `.docx` document and a `.csv` statistics report.

**Important:** Highlight text with Word's colored background text-highlighting feature. Do NOT use strikethrough or change text color. Never overwrite the original document.

## Specifications

- [Product requirements](docs/PRODUCT_REQUIREMENTS.md)
- [Architecture and FSM](docs/ARCHITECTURE.md)
- [Test and release plan](docs/TEST_PLAN.md)
- [Implementation phases](docs/IMPLEMENTATION_PLAN.md)
- [Instructions for Codex](AGENTS.md)
- [Example term list](examples/terms.csv)
- [v0.5 status](docs/V05_STATUS.md)
- [v0.5 test report](docs/TEST_REPORT_V05.md)
- [v0.5 roadmap](docs/ROADMAP.md)
- [v0.5 changelog](CHANGELOG.md)
- [Master test plan](docs/MASTER_TEST_PLAN_V05.md)
- [FSM test plan](docs/FSM_TEST_PLAN_V05.md)
- [Requirements traceability](docs/V05_REQUIREMENTS_TRACEABILITY.md)
- [Manual acceptance plan](docs/UAT_PLAN_V05.md)
- [Translation lookup](docs/TRANSLATION_LOOKUP.md)

## Development

Use Python 3.12+, PySide6, python-docx/lxml, and pytest. Package a Windows test executable with PyInstaller. See AGENTS.md for the exact definition of done.

No cloud services, AI analysis, telemetry, or transmission of manuscript content. Input and output files stay on the user's computer.

## Current v0.5 checkpoint

I.8B24A/.1/.2, I.8B24B, I.8B24C and I.8B26C are technically implemented. The full regression suite currently reports 180 passed tests. PyMuPDF remains subject to `DISTRIBUTION_LICENSE_PENDING`; pypdf remains the BSD-3-Clause secondary parser. No OCR, database migration, parser replacement or cloud service is included.

The translation lookup module provides a local DOCX/PDF viewer with an Excel `Source`/`Translation` dictionary. Click a marked word or expression to see its translation; originals are read-only and unchanged. Direct mouse hover inside Microsoft Word or Acrobat is not provided by the public host APIs, so this module is the internal fallback. Word selection integration remains a possible separate Office add-in project.

## Translation Risk Scanner v0.1

The separate `risk_gui_entry` workflow scans literal, configurable CSV risk rules in a DOCX and writes a new highlighted DOCX plus one-row-per-occurrence revision CSV. Findings are possible risks for human review only. See `docs/RISK_SCANNER_REQUIREMENTS.md`.
