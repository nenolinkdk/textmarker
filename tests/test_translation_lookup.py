from zipfile import ZipFile

from textmarker.translation_lookup import find_translation, load_xlsx_dictionary, make_lookup_html


def test_translation_lookup_supports_longest_expression_and_case_insensitive_matches():
    terms = {'new york': ('New York',), 'new': ('ny',)}
    assert find_translation('Besøg NEW YORK i morgen.', terms) == ('new york', ('New York',))
    html = make_lookup_html('Besøg New York.', terms)
    assert 'lookup:New%20York' in html or 'lookup:New York' in html


def test_translation_lookup_reads_source_translation_columns(tmp_path):
    source = tmp_path / 'terms.xlsx'
    with ZipFile(source, 'w') as archive:
        archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="worksheet"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Source</t></is></c><c r="B1" t="inlineStr"><is><t>Translation</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Hello</t></is></c><c r="B2" t="inlineStr"><is><t>Hej</t></is></c></row><row r="3"><c r="A3" t="inlineStr"><is><t>Good morning</t></is></c><c r="B3" t="inlineStr"><is><t>God morgen</t></is></c></row></sheetData></worksheet>')
    terms = load_xlsx_dictionary(source)
    assert terms['hello'] == ('Hej',)
    assert terms['good morning'] == ('God morgen',)
