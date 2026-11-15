from html import escape

from textmarker.ui.result_controls import combined_guide_path
from textmarker.ui.step_guide import _steps


def test_terminology_guides_are_complete_in_all_six_locales():
    required = {
        'da': ('Indlæs eksempeltermer', '+ Nyt begreb', '+ Tilføj term', 'Hello', 'Hej'),
        'en': ('Load example terms', '+ New concept', '+ Add term', 'Hello', 'Hej'),
        'fr': ('Charger les termes d’exemple', '+ Nouveau concept', '+ Ajouter un terme', 'Hello', 'Hej'),
        'sv': ('Läs in exempeltermer', '+ Nytt koncept', '+ Lägg till term', 'Hello', 'Hej'),
        'nb': ('Last inn eksempeltermer', '+ Nytt konsept', '+ Legg til term', 'Hello', 'Hej'),
        'de': ('Beispielterme laden', '+ Neues Konzept', '+ Begriff hinzufügen', 'Hello', 'Hej'),
    }
    for locale, phrases in required.items():
        content = combined_guide_path('terminology.overview', locale).read_text(encoding='utf-8')
        for phrase in phrases:
            assert phrase in content
        assert 'concept_id,term_id,language,term,definition,subject_field,source_reference,approval_status,client_id,project_id' in content
        for step in _steps('Terminology', locale):
            assert escape(step[0]) in content
            assert escape(step[1]) in content


def test_english_and_french_terminology_guides_do_not_use_danish_workflow_fragments():
    for locale in ('en', 'fr'):
        content = combined_guide_path('terminology.overview', locale).read_text(encoding='utf-8')
        assert 'Klik Indlæs' not in content
        assert 'Opret et begreb' not in content
        assert 'Importér CSV' not in content

