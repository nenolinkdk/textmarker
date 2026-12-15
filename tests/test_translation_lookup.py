from zipfile import ZipFile

from textmarker.translation_lookup import build_word_index, entries_for_lookup, find_translation, load_xlsx_dictionary, make_lookup_html
from textmarker.translation_comments import create_translation_comment_copy
from docx import Document
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from textmarker.ui.translation_lookup_window import TranslationLookupWindow


def test_translation_lookup_supports_longest_expression_and_case_insensitive_matches():
    terms = {'new york': ('New York',), 'new': ('ny',)}
    assert find_translation('Besøg NEW YORK i morgen.', terms) == ('new york', ('New York',))
    html = make_lookup_html('Besøg New York.', terms)
    assert 'lookup:direct:New%20York' in html


def test_related_lookup_returns_direct_then_longer_expressions_without_duplicates():
    terms = {'avhør': ('afhøring',), 'avhør av vitner': ('vidneafhøring',), 'gjennomføre et avhør': ('foretage en afhøring',), 'avhør av mistenkte': ('afhøring af mistænkte',)}
    entries = entries_for_lookup('avhør', terms, True, build_word_index(terms))
    assert entries[0].source == 'avhør'
    assert {entry.source for entry in entries[1:]} == {'avhør av mistenkte', 'avhør av vitner', 'gjennomføre et avhør'}
    assert entries[0].related is False and all(entry.related for entry in entries[1:])
    html = make_lookup_html('Et avhør.', terms, True, build_word_index(terms))
    assert html.count('lookup:') == 1
    assert len(entries_for_lookup('avhør', terms, False)) == 1


def test_translation_lookup_reads_source_translation_columns(tmp_path):
    source = tmp_path / 'terms.xlsx'
    with ZipFile(source, 'w') as archive:
        archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="worksheet"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Source</t></is></c><c r="B1" t="inlineStr"><is><t>Translation</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Hello</t></is></c><c r="B2" t="inlineStr"><is><t>Hej</t></is></c></row><row r="3"><c r="A3" t="inlineStr"><is><t>Good morning</t></is></c><c r="B3" t="inlineStr"><is><t>God morgen</t></is></c></row></sheetData></worksheet>')
    terms = load_xlsx_dictionary(source)
    assert terms['hello'] == ('Hej',)
    assert terms['good morning'] == ('God morgen',)
    assert load_xlsx_dictionary(source, has_header=False)['source'] == ('Translation',)


def test_translation_word_copy_preserves_source_and_adds_native_comments(tmp_path):
    source = tmp_path / 'source.docx'
    output = tmp_path / 'translated-comments.docx'
    doc = Document()
    doc.add_paragraph('Hello world.')
    doc.save(source)
    before = source.read_bytes()
    count = create_translation_comment_copy(source, output, {'hello': ('Hej', 'Goddag')})
    assert count == 1 and source.read_bytes() == before
    with ZipFile(output) as archive:
        assert 'word/comments.xml' in archive.namelist()
        assert 'Hej / Goddag' in archive.read('word/comments.xml').decode('utf-8')


def test_hover_popup_is_delayed_persistent_scrollable_and_closes_after_leave():
    app = QApplication.instance() or QApplication([])
    window = TranslationLookupWindow()
    window.dictionary = {'avhør': ('afhøring',), 'avhør av vitner': ('vidneafhøring',)}
    window.word_index = build_word_index(window.dictionary)
    window.current_hover = 'lookup:direct:avh%C3%B8r'
    window.show_hover_translation()
    assert window.hover_popup is not None and window.hover_popup.isVisible()
    assert window.hover_timer.interval() == 350
    assert window.close_hover_timer.interval() == 500
    popup = window.hover_popup
    window.close_hover_timer.start()
    window.close_hover_timer.stop()  # simulated return to the marker/popup cancels close
    assert popup.isVisible()
    window.schedule_hover_close()
    QTest.qWait(550)
    app.processEvents()
    assert window.hover_popup is None
    window.close()


def test_hover_popup_replaces_previous_popup_without_changing_click_path():
    app = QApplication.instance() or QApplication([])
    window = TranslationLookupWindow()
    window.dictionary = {'one': ('en',), 'two': ('to',)}
    window.word_index = build_word_index(window.dictionary)
    window.current_hover = 'lookup:direct:one'
    window.show_hover_translation()
    first = window.hover_popup
    window.current_hover = 'lookup:direct:two'
    window.show_hover_translation()
    assert window.hover_popup is not None and window.hover_popup is not first
    assert not first.isVisible()
    window.close()
