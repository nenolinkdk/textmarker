import csv
from pathlib import Path

import pytest

from textmarker.terminology.csv_io import (
    CANONICAL_FIELDS,
    canonical_mapping,
    canonical_format_text,
    export_csv,
    import_csv,
    preview_csv,
    validate_mapping,
)
from textmarker.terminology.repository import TerminologyRepository
from textmarker.ui.result_controls import combined_guide_path
from textmarker.ui.step_guide import _steps


EXAMPLE = Path(__file__).parents[1] / "data" / "examples" / "terminology_import.csv"


def _mapping():
    return {field: field for field in CANONICAL_FIELDS}


def test_canonical_schema_and_example_are_exact_and_valid():
    preview = preview_csv(EXAMPLE)
    assert preview.headers == CANONICAL_FIELDS
    assert len(preview.rows) >= 5
    assert validate_mapping(preview, _mapping()) == []
    assert "concept_id,term_id,language,term,definition,subject_field,source_reference,approval_status,client_id,project_id" in canonical_format_text()
    assert canonical_mapping(preview.headers) == {field: field for field in CANONICAL_FIELDS}


@pytest.mark.parametrize("bom,delimiter", [(False, ","), (True, ";")])
def test_import_accepts_utf8_bom_and_supported_delimiters(tmp_path, bom, delimiter):
    path = tmp_path / "input.csv"
    rows = [CANONICAL_FIELDS, ('C1', 'T1', 'da', 'æ ø å', 'definition', 'teknik', 'test', 'preferred', 'client', 'project')]
    text = '\n'.join(delimiter.join(row) for row in rows) + '\n'
    path.write_text(text, encoding='utf-8-sig' if bom else 'utf-8')
    repo = TerminologyRepository(tmp_path / ('bom.sqlite' if bom else 'plain.sqlite'))
    result = import_csv(repo, path, canonical_mapping(preview_csv(path).headers))
    assert result['rows'] == 1
    assert repo.search()[0].term == 'æ ø å'


def test_example_import_export_and_reimport_round_trip(tmp_path):
    first = TerminologyRepository(tmp_path / "first.sqlite")
    result = import_csv(first, EXAMPLE, _mapping())
    assert result["rows"] >= 5
    exported = export_csv(first, tmp_path / "export.csv")
    second = TerminologyRepository(tmp_path / "second.sqlite")
    result2 = import_csv(second, exported, _mapping())
    assert result2["rows"] == result["rows"]
    assert sorted(t.term for t in second.search()) == sorted(t.term for t in first.search())


def test_import_rejects_missing_required_fields_and_invalid_status(tmp_path):
    missing = tmp_path / "missing.csv"
    missing.write_text("concept_id,term,language\nC1,,da\n", encoding="utf-8")
    preview = preview_csv(missing)
    assert validate_mapping(preview, {"concept_id": "concept_id", "term": "term", "language": "language"})
    bad = tmp_path / "bad.csv"
    bad.write_text("concept_id,term,language,approval_status\nC1,term,da,not-a-status\n", encoding="utf-8")
    with pytest.raises(ValueError, match="approval_status"):
        import_csv(TerminologyRepository(tmp_path / "bad.sqlite"), bad, {"concept_id": "concept_id", "term": "term", "language": "language", "approval_status": "approval_status"})


def test_duplicate_concept_ids_are_rejected_without_overwriting(tmp_path):
    repo = TerminologyRepository(tmp_path / "dup.sqlite")
    import_csv(repo, EXAMPLE, _mapping())
    with pytest.raises(ValueError, match="Concept findes allerede"):
        import_csv(repo, EXAMPLE, _mapping())
    assert len(repo.search()) == 5


def test_unicode_terms_round_trip(tmp_path):
    source = tmp_path / "unicode.csv"
    unicode_term = ''.join(chr(value) for value in (0x00e6, 0x20, 0x00f8, 0x20, 0x00e5, 0x20, 0x00e9, 0x0074, 0x00e9))
    source.write_text(
        "concept_id,term_id,language,term,definition,subject_field,source_reference,approval_status,client_id,project_id\n"
        + "CUNIC,TUNIC,da," + unicode_term + ",Unicode,teknik,test,preferred,client,project\n",
        encoding="utf-8",
    )
    repo = TerminologyRepository(tmp_path / "unicode.sqlite")
    import_csv(repo, source, _mapping())
    out = export_csv(repo, tmp_path / "unicode-out.csv")
    assert "æ ø å été" in out.read_text(encoding="utf-8-sig")


def test_terminology_steps_are_present_in_combined_manual():
    steps = _steps("Terminology", "da")
    manual = combined_guide_path("terminology.overview", "da").read_text(encoding="utf-8")
    assert len(steps) >= 6
    for title, instruction, example, expected in steps:
        for text in (title, instruction, example, expected):
            assert text in manual
    assert "concept_id,term_id,language,term,definition,subject_field,source_reference,approval_status,client_id,project_id" in manual


