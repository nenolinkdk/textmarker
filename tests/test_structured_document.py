from docx import Document

from textmarker.pdf_docx_checker.structured_document import (
    extract_structured_docx, normalize_trace, reconstruct_raw, validate_document,
)


def test_normalization_keeps_traceable_positions_for_unicode_and_ligatures():
    traced = normalize_trace("  ﬁord — café\n næste  ")
    assert traced.normalized == "fiord — café næste"
    assert len(traced.normalized_to_raw) == len(traced.normalized)
    assert "unicode-ligature" in traced.transformations
    assert traced.normalized_to_raw[0] == 2


def test_structured_docx_keeps_paragraphs_runs_breaks_tabs_and_reconstructs(tmp_path):
    source = tmp_path / "structured.docx"
    doc = Document(); paragraph = doc.add_paragraph()
    paragraph.add_run("Første ").bold = True
    paragraph.add_run("ﬁgur\nanden\tkolonne")
    doc.add_paragraph("Næste afsnit")
    doc.save(source)
    model = extract_structured_docx(source)
    assert model.kind == "docx"
    assert len(model.paragraphs) == 2
    assert len(model.paragraphs[0].runs) == 2
    assert model.paragraphs[0].runs[1].manual_breaks == ("line",)
    assert model.paragraphs[0].runs[1].tabs == 1
    assert [boundary.kind for boundary in model.paragraphs[0].boundaries] == ["paragraph", "line", "paragraph"]
    assert model.paragraphs[0].boundaries[-1].raw_offset == len(model.paragraphs[0].raw)
    assert all(boundary.token_index >= 0 for boundary in model.paragraphs[0].boundaries)
    assert reconstruct_raw(model) == "Første ﬁgur\nanden\tkolonne\nNæste afsnit"
    assert validate_document(model) == ()


def test_structured_docx_ids_and_normalized_text_are_deterministic(tmp_path):
    source = tmp_path / "stable.docx"; doc = Document(); doc.add_paragraph("Én"); doc.save(source)
    first = extract_structured_docx(source); second = extract_structured_docx(source)
    assert first == second
    assert first.paragraphs[0].paragraph_id == "body-p1-p1"
    assert first.normalized_text == "Én"
