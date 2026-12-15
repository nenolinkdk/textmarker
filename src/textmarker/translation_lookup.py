from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import html
import re

_NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def load_xlsx_dictionary(path: str | Path, *, has_header: bool = True) -> dict[str, tuple[str, ...]]:
    """Read the first worksheet's Source/Translation columns without a new dependency."""
    with ZipFile(path) as archive:
        shared = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            root = ET.fromstring(archive.read('xl/sharedStrings.xml'))
            shared = [''.join(t.text or '' for t in item.findall('.//x:t', _NS)) for item in root.findall('x:si', _NS)]
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        rels = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        rel_map = {r.attrib['Id']: r.attrib['Target'] for r in rels}
        sheet = workbook.find('x:sheets/x:sheet', _NS)
        if sheet is None:
            raise ValueError('Excel-filen indeholder ingen ark')
        target = rel_map[sheet.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
        sheet_path = 'xl/' + target.lstrip('/') if not target.startswith('xl/') else target
        root = ET.fromstring(archive.read(sheet_path))
        rows = []
        for row in root.findall('.//x:sheetData/x:row', _NS):
            values = {}
            for cell in row.findall('x:c', _NS):
                ref = cell.attrib.get('r', '')
                col = re.match(r'[A-Z]+', ref)
                if not col:
                    continue
                value = cell.find('x:v', _NS)
                if cell.attrib.get('t') == 'inlineStr':
                    text = ''.join(t.text or '' for t in cell.findall('.//x:t', _NS))
                else:
                    text = '' if value is None else value.text or ''
                if cell.attrib.get('t') == 's' and text:
                    text = shared[int(text)]
                values[col.group()] = text
            rows.append(values)
    nonempty = next((index for index, row in enumerate(rows) if row.get('A', '').strip() or row.get('B', '').strip()), None)
    if nonempty is None:
        raise ValueError('Excel-filen indeholder ingen ordlisteposter')
    if has_header:
        start = nonempty + 1
    else:
        start = nonempty
    result = defaultdict(list)
    for row in rows[start:]:
        source, translation = row.get('A', '').strip(), row.get('B', '').strip()
        if source and translation and translation not in result[source.casefold()]:
            result[source.casefold()].append(translation)
    return {key: tuple(value) for key, value in result.items()}


def find_translation(text: str, dictionary: dict[str, tuple[str, ...]]) -> tuple[str, tuple[str, ...]] | None:
    folded = text.casefold()
    for source in sorted(dictionary, key=lambda item: (-len(item), item)):
        if re.search(rf'(?<!\w){re.escape(source)}(?!\w)', folded, re.UNICODE):
            return source, dictionary[source]
    return None


def make_lookup_html(text: str, dictionary: dict[str, tuple[str, ...]]) -> str:
    pattern = re.compile(rf'(?<!\w)({"|".join(re.escape(s) for s in sorted(dictionary, key=lambda item: (-len(item), item))) })(?!\w)', re.IGNORECASE | re.UNICODE)
    parts, cursor = [], 0
    for match in pattern.finditer(text):
        parts.append(html.escape(text[cursor:match.start()]))
        word = match.group(1)
        parts.append(f'<a href="lookup:{html.escape(word, quote=True)}">{html.escape(word)}</a>')
        cursor = match.end()
    parts.append(html.escape(text[cursor:]))
    return ''.join(parts).replace('\n', '<br>')
