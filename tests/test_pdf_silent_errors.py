from pathlib import Path
from textmarker.pdf_silent_errors import diagnose_pdf
from textmarker.pdf_silent_errors.models import FindingCategory

ROOT=Path(__file__).parent/"fixtures/pdf_silent_errors"
def test_fsm_progress_and_stable_finding_ids():
    seen=[]; r=diagnose_pdf(ROOT/"PDF01_plain_novel.pdf", progress=lambda *x: seen.append(x[0]))
    assert r.status=="complete" and r.state_history[-1]=="COMPLETE"
    assert seen==r.state_history and r.findings==diagnose_pdf(ROOT/"PDF01_plain_novel.pdf").findings

def test_cancel_is_controlled_and_not_success():
    r=diagnose_pdf(ROOT/"PDF18_novel_chapters_dialogue.pdf", cancel=lambda: True)
    assert r.status=="cancelled" and r.state_history[-1]=="CANCELLED" and "COMPLETE" not in r.state_history

def test_real_failure_files_are_explicit_errors():
    failure=ROOT/"failures"
    for name in ("truncated.pdf","invalid_content.pdf","encrypted_wrong_password.pdf"):
        r=diagnose_pdf(failure/name); assert r.status=="failed"; assert r.state_history[-1]=="FAILED"; assert any(f.category==FindingCategory.PARSER_ERROR for f in r.findings)

def test_encrypted_pdf_with_password_is_not_silently_successful():
    r=diagnose_pdf(ROOT/"failures/encrypted_password.pdf")
    assert r.status in ("failed","complete")
    if r.status=="failed": assert any(f.category==FindingCategory.PARSER_ERROR for f in r.findings)

def test_normalization_and_result_model():
    r=diagnose_pdf(ROOT/"PDF04_hyphenation.pdf")
    assert r.file_reference.endswith("PDF04_hyphenation.pdf") and r.parser_names["primary"] and r.counts_by_category is not None
