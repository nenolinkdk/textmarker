from pathlib import Path
from shutil import copy2
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile
from lxml import etree
import re
from textmarker.translation_lookup import build_word_index, entries_for_lookup

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
COMMENTS_TYPE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments'
NS = {'w': W}


def _w(tag):
    return f'{{{W}}}{tag}'


def create_translation_comment_copy(source, destination, dictionary, *, include_related=True):
    """Create a new DOCX with translation comments while preserving the source package."""
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError('Word-kopien skal gemmes som en ny fil.')
    copy2(source, destination)
    with ZipFile(destination) as archive:
        names = archive.namelist()
        document = etree.fromstring(archive.read('word/document.xml'))
        rels = etree.fromstring(archive.read('word/_rels/document.xml.rels'))
        content = etree.fromstring(archive.read('[Content_Types].xml'))
        comments = etree.fromstring(archive.read('word/comments.xml')) if 'word/comments.xml' in names else etree.Element(_w('comments'), nsmap={'w': W})
        used = {int(node.get(_w('id'))) for node in comments.findall(_w('comment')) if node.get(_w('id'), '').lstrip('-').isdigit()}
        next_id = max(used, default=-1) + 1
        added = 0
        word_index = build_word_index(dictionary)
        for paragraph in document.xpath('.//w:body/w:p', namespaces=NS):
            runs = paragraph.xpath('./w:r', namespaces=NS)
            text = ''.join(''.join(run.xpath('.//w:t/text()', namespaces=NS)) for run in runs)
            if not text:
                continue
            occupied = set()
            candidates = [(source_key, False) for source_key in sorted(dictionary, key=lambda value: (-len(value), value))]
            if include_related:
                candidates.extend((word, True) for word in re.findall(r'\w+', text, re.UNICODE) if word.casefold() in word_index)
            for source_key, is_related in candidates:
                start = text.casefold().find(source_key.casefold())
                if start < 0:
                    continue
                end = start + len(source_key)
                for run in runs:
                    run_text = ''.join(run.xpath('.//w:t/text()', namespaces=NS))
                    run_start = text.find(run_text)
                    run_end = run_start + len(run_text)
                    if not run_text or run_start < 0 or start < run_end and end > run_start:
                        if run_text and run_start >= 0 and start < run_end and end > run_start and id(run) not in occupied:
                            occupied.add(id(run))
                            cid = next_id
                            next_id += 1
                            begin = etree.Element(_w('commentRangeStart'), {_w('id'): str(cid)})
                            finish = etree.Element(_w('commentRangeEnd'), {_w('id'): str(cid)})
                            reference_run = etree.Element(_w('r'))
                            reference_props = etree.SubElement(reference_run, _w('rPr'))
                            style = etree.SubElement(reference_props, _w('rStyle'))
                            style.set(_w('val'), 'CommentReference')
                            reference = etree.SubElement(reference_run, _w('commentReference'))
                            reference.set(_w('id'), str(cid))
                            index = paragraph.index(run)
                            paragraph.insert(index, begin)
                            paragraph.insert(index + 2, finish)
                            paragraph.insert(index + 3, reference_run)
                            comment = etree.SubElement(comments, _w('comment'), {_w('id'): str(cid), _w('author'): 'Nenolink Text Tools', _w('date'): '2026-01-01T00:00:00Z'})
                            cp = etree.SubElement(comment, _w('p'))
                            ct = etree.SubElement(etree.SubElement(cp, _w('r')), _w('t'))
                            entries = entries_for_lookup(source_key, dictionary, include_related, word_index)
                            direct = [entry for entry in entries if not entry.related]
                            related = [entry for entry in entries if entry.related]
                            lines = []
                            if direct:
                                lines.append('Direkte fund:\n' + '\n'.join(f'{entry.source} → {" / ".join(entry.translations)}' for entry in direct))
                            if related:
                                lines.append('Relaterede udtryk:\n' + '\n'.join(f'{entry.source} → {" / ".join(entry.translations)}' for entry in related))
                            ct.text = f'[{source_key}]\n' + '\n\n'.join(lines)
                            added += 1
                            break
        if not added:
            return 0
        rel_ids = {node.get('Id') for node in rels}
        rid, number = 'rIdTranslationComments', 1
        while rid in rel_ids:
            number += 1
            rid = f'rIdTranslationComments{number}'
        etree.SubElement(rels, f'{{{PKG}}}Relationship', Id=rid, Type=COMMENTS_TYPE, Target='comments.xml')
        if not any(node.get('PartName') == '/word/comments.xml' for node in content):
            etree.SubElement(content, '{http://schemas.openxmlformats.org/package/2006/content-types}Override', PartName='/word/comments.xml', ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml')
        payload = {
            'word/document.xml': etree.tostring(document, xml_declaration=True, encoding='UTF-8', standalone='yes'),
            'word/_rels/document.xml.rels': etree.tostring(rels, xml_declaration=True, encoding='UTF-8', standalone='yes'),
            'word/comments.xml': etree.tostring(comments, xml_declaration=True, encoding='UTF-8', standalone='yes'),
            '[Content_Types].xml': etree.tostring(content, xml_declaration=True, encoding='UTF-8', standalone='yes'),
        }
    tmp = NamedTemporaryFile(delete=False, suffix='.docx', dir=str(destination.parent))
    tmp.close()
    with ZipFile(tmp.name, 'w', ZIP_DEFLATED) as target:
        with ZipFile(destination) as original:
            for name in original.namelist():
                target.writestr(name, payload.get(name, original.read(name)))
        if 'word/comments.xml' not in names:
            target.writestr('word/comments.xml', payload['word/comments.xml'])
    Path(tmp.name).replace(destination)
    return added
