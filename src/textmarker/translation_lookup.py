from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import html
import re
from dataclasses import dataclass
from urllib.parse import quote

_NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
_STOPWORDS = {'a', 'an', 'and', 'at', 'av', 'de', 'det', 'du', 'en', 'et', 'for', 'i', 'in', 'is', 'it', 'med', 'og', 'of', 'om', 'på', 'the', 'til', 'to', 'ved'}


@dataclass(frozen=True)
class LookupEntry:
    source: str
    translations: tuple[str, ...]
    related: bool = False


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


def build_word_index(dictionary: dict[str, tuple[str, ...]]) -> dict[str, tuple[str, ...]]:
    index = defaultdict(list)
    for source in dictionary:
        for word in set(re.findall(r'\w+', source, re.UNICODE)):
            if word.casefold() in _STOPWORDS:
                continue
            if source not in index[word.casefold()]:
                index[word.casefold()].append(source)
    return {word: tuple(values) for word, values in index.items()}


def related_entries(word: str, dictionary: dict[str, tuple[str, ...]], word_index=None) -> tuple[LookupEntry, ...]:
    index = word_index or build_word_index(dictionary)
    sources = index.get(word.casefold(), ())
    return tuple(LookupEntry(source, dictionary[source], True) for source in sorted(sources, key=lambda value: (-len(value), value.casefold())))


def entries_for_lookup(word: str, dictionary: dict[str, tuple[str, ...]], include_related=True, word_index=None) -> tuple[LookupEntry, ...]:
    direct = (LookupEntry(word, dictionary[word.casefold()], False),) if word.casefold() in dictionary else ()
    related = related_entries(word, dictionary, word_index) if include_related else ()
    seen = {entry.source.casefold() for entry in direct}
    return direct + tuple(entry for entry in related if entry.source.casefold() not in seen)


def make_lookup_html(text: str, dictionary: dict[str, tuple[str, ...]], include_related=True, word_index=None) -> str:
    candidates = []
    for source in sorted(dictionary, key=lambda item: (-len(item), item)):
        pattern = re.compile(rf'(?<!\w)({re.escape(source)})(?!\w)', re.IGNORECASE | re.UNICODE)
        candidates.extend((match.start(), match.end(), match.group(1), 'direct') for match in pattern.finditer(text))
    if include_related:
        index = word_index or build_word_index(dictionary)
        for match in re.finditer(r'\w+', text, re.UNICODE):
            if match.group(0).casefold() in index:
                candidates.append((match.start(), match.end(), match.group(0), 'related'))
    chosen = []
    for candidate in sorted(candidates, key=lambda item: (item[0], 0 if item[3] == 'direct' else 1, -(item[1] - item[0]))):
        if any(candidate[0] < other[1] and candidate[1] > other[0] for other in chosen):
            continue
        chosen.append(candidate)
    parts, cursor = [], 0
    for start, end, word, kind in sorted(chosen):
        parts.append(html.escape(text[cursor:start]))
        label = 'Directt fund' if kind == 'direct' else 'Relateret udtryk'
        parts.append(f'<a href="lookup:{kind}:{quote(word)}" title="{label}">{html.escape(word)}</a>')
        cursor = end
    parts.append(html.escape(text[cursor:]))
    return ''.join(parts).replace('\n', '<br>')
