from textmarker.ui.result_controls import combined_guide_path
from textmarker.ui.step_guide import _steps


def test_terminology_manual_uses_responsive_html_table():
    html = combined_guide_path('terminology.overview', 'da').read_text(encoding='utf-8')
    assert '<table>' in html
    assert '<th>Kolonne</th>' in html
    assert 'concept_id' in html and 'approval_status' in html
    assert 'table-layout:fixed' in html


def test_terminology_workflow_steps_are_concrete():
    steps = _steps('Terminology', 'da')
    joined = ' '.join(' '.join(step) for step in steps)
    for label in ('Vis filformat', 'Gem eksempel som', 'Importér CSV', 'Eksportér CSV'):
        assert label in joined
    assert len(steps) >= 6

