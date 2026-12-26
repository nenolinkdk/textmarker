# v0.5 Master Test Plan

## Scope and strategy

The product is tested locally and offline at unit, integration, GUI, package-smoke and manual-acceptance level. Deterministic behavior belongs in pytest; visual Word/Windows behavior remains a manual gate. Performance benchmarks are separate from the regression gate.

## Environments and data

The supported development target is Windows x64, Python 3.12, PySide6/Shiboken6 6.7.3 and pytest 8+. Runtime dependencies are `python-docx`, `lxml`, PyMuPDF and pypdf as declared in `pyproject.toml`. CI uses `windows-latest`, Python 3.12 and the declared test extras. Fixtures are synthetic and local; no customer data may enter Git or CI.

## Test levels and groups

| Group | Evidence | Gate |
|---|---|---|
| Core matching, normalization and DOCX integrity | `test_matching.py`, `test_docx_integration.py`, `test_unicode_safety.py` | Automated |
| PDF–DOCX and risk workflows | `test_pdf_docx_checker.py`, `test_comparison_*`, `test_risk_*` | Automated |
| PDF silent errors | `test_pdf_silent_errors.py`, I.8B24A1 matrix/benchmarks | Automated + performance |
| GUI/navigation/localization | `test_launcher.py`, phase I.7/I.79 tests, guide tests | Automated; visual follow-up |
| Terminology, rules and project workflow | `test_terminology_*`, `test_phase_i77*`, `test_controller.py` | Automated |
| Sensitive language | `test_sensitive_language.py` | Automated; manual Word follow-up |
| Frozen Windows build | `build_v05.ps1`, TEST.exe smoke test | Build gate |
| User acceptance | `docs/UAT_PLAN_V05.md` | Manual gate |

## Traceability and defect policy

Every accepted requirement must link to implementation, a test ID and evidence in `V05_REQUIREMENTS_TRACEABILITY.md`. Defects are P0 (data loss/security), P1 (core workflow failure), P2 (important degraded behavior), or P3 (cosmetic/documentation). A test that passes locally but fails in CI is a release-blocking P1 until reproduced and explained.

## Gates

`LOCAL_TEST_PASS` requires the full pytest suite to pass. `CI_PASS` requires the GitHub Actions workflow to pass. `FSM_VERIFIED`, `PERFORMANCE_VERIFIED`, `BUILD_SMOKE_PASS` and `MANUAL_ACCEPTANCE_PASS` are separate claims. `DISTRIBUTION_LICENSE_CLEARED` remains false while `DISTRIBUTION_LICENSE_PENDING` applies to PyMuPDF. Release readiness requires all required gates and explicit approval.

## Stop criteria

Stop on unexplained test nondeterminism, an unhandled parser/worker exception, original-file mutation, a false success state, missing bundled resource, failed CI, or a licensing blocker. OCR and I.8B26A/B/I.8B27/I.9 work are planned only.

## Translation lookup coverage

The lookup module is tested at parser/matching, read-only viewer and DOCX-copy levels. Coverage includes `.xlsx` loading, optional header row, duplicate translations, whole-word/case-insensitive matching, longest expressions, click/mouseover presentation, original preservation and native comment XML. Large-list timing is diagnostic only: the supplied list loaded as 8,788 unique sources, and simulated 100/300/500-page rendering took approximately 324/228/355 ms. Word comment appearance remains manual and version-dependent.
# I.8B24E alignment review gate

The current flat line/paragraph comparison is recorded as a failed manual-acceptance baseline. A future alignment revision must test content and structural categories separately, including 1:1, 1:N, N:1 and N:M relations, confidence calibration and Word anchor placement. No customer documents are part of automated fixtures.
# E.1 structured document model

Automated coverage validates traced normalization, PDF/DOCX structural fields, raw reconstruction, stable IDs, manual breaks, tabs and validation. Alignment and classification remain excluded until E.2/E.3.
# E.2 alignment coverage

Automated tests cover exact 1:1, 1:N, N:1, unmatched passages, uncertain relations, deterministic IDs, repeated text order and the prohibition against treating alignment differences as findings. Scale/quality fixtures and measured precision/recall remain planned.
# E.2.1/E.3 quality coverage

Reference metrics use complete alignment relations as units. E.3 tests identical text, line-break equivalence, concrete missing/extra/changed tokens, ligatures, Unicode and diagnostic-only weak/unmatched alignments. Precision/recall are reported separately from internal confidence.
# E.4 structural coverage

Tests cover moved boundaries, merged/split paragraphs, visual-line exclusion, uncertain alignment, reversible operations and plan validation. Physical DOCX correction is explicitly excluded.
# E.5–E.7 coverage

Projection tests verify strict filtering, green structural metadata, comments and duplicate-ID rejection. Comparative tests use real synthetic PDF/DOCX files. GUI/export integration is explicitly pending verified stable-ID-to-run position resolution.
# E.7.1 resolver coverage

Actual synthetic DOCX tests cover multi-run spans, typography, Unicode/ligature-capable text, repeated positions, raw/context mismatch and changed source rejection. Physical export and 10/100/1,000/2,000 resolver-driven exports remain runtime-gate work.
