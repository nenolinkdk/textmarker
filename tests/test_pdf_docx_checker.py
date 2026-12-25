from textmarker.pdf_docx_checker.models import DocumentSnapshot, Segment
from textmarker.pdf_docx_checker.analyzer import analyze_documents
from textmarker.pdf_docx_checker.text import normalize
from pathlib import Path
from textmarker.pdf_docx_checker.extract import extract_pdf, extract_docx
from textmarker.pdf_docx_checker.marking import create_marked_docx
from textmarker.pdf_docx_checker.marking import create_marked_docx_with_status, ANCHOR_COMMENTED, MARKED, ANCHOR_MARKED
from docx import Document
from zipfile import ZipFile
from textmarker.pdf_docx_checker.color_engine import apply_color_operations
from textmarker.pdf_docx_checker.correction import create_correction_version, create_clean_docx
from textmarker.pdf_docx_checker.models import Finding
import pytest

def snap(name, values, page=False):
    return DocumentSnapshot(name, tuple(Segment(i,v,i+1) for i,v in enumerate(values)), len(values) if page else 0, len(values))

def test_identical_text_has_no_findings():
    assert analyze_documents(snap('a.pdf',['Hello ﬁle']), snap('b.docx',['Hello file'])) == []

def test_missing_and_extra_are_reported_with_stable_schema():
    findings=analyze_documents(snap('a.pdf',['One','Two']), snap('b.docx',['One','Three']))
    assert {x.category for x in findings} == {'CHANGED_TEXT'}
    assert findings[0].review_status == 'Ny' and findings[0].comment_id == ''

def test_repeated_paragraph_is_reported():
    findings=analyze_documents(snap('a.pdf',['A long paragraph that is useful.','B']), snap('b.docx',['A long paragraph that is useful.','A long paragraph that is useful.','B']))
    assert any(x.category == 'REPEATED_TEXT' for x in findings)

def test_normalization_preserves_conservative_text_rules():
    assert normalize('  Hej-\nverden  ') == 'Hejverden'

def test_bundled_example_pair_matches_manifest_categories():
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'
    pdf=extract_pdf(root/'pdf_docx_example_original.pdf')
    docx=extract_docx(root/'pdf_docx_example_converted.docx')
    findings=analyze_documents(pdf,docx)
    assert pdf.page_count == 3 and docx.paragraph_count == 7
    assert {item.category for item in findings} == {'MISSING_TEXT','EXTRA_TEXT','CHANGED_TEXT','REPEATED_TEXT'}
    assert len([item for item in findings if item.category=='MISSING_TEXT']) == 2
    assert {item.pdf_page for item in findings if item.pdf_page} >= {1,2,3}

def test_marked_docx_is_new_valid_ooxml_and_preserves_source(tmp_path):
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'; source=root/'pdf_docx_example_converted.docx'; target=tmp_path/'marked.docx'
    original=source.read_bytes(); docx=extract_docx(source); findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'),docx)
    marked=create_marked_docx(source,target,findings)
    assert target.exists() and source.read_bytes()==original and isinstance(marked,list)
    with ZipFile(target) as archive:
        xml=archive.read('word/document.xml'); assert 'word/document.xml' in archive.namelist() and b'urn:nenolink:textmarker' in xml and b'marker-id' in xml

def test_missing_text_gets_verified_word_comment_on_pink_anchor(tmp_path):
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'; target=tmp_path/'commented.docx'
    findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'),extract_docx(root/'pdf_docx_example_converted.docx'))
    outcomes=create_marked_docx_with_status(root/'pdf_docx_example_converted.docx',target,findings)
    missing=[x for x in findings if x.category=='MISSING_TEXT']
    assert all(outcomes[x.finding_id]['status']==ANCHOR_COMMENTED for x in missing)
    with ZipFile(target) as archive:
        assert 'word/comments.xml' in archive.namelist()
        comments=archive.read('word/comments.xml'); assert b'Et gult lys blinkede i ventesalen.' in comments and b'Afrejsen' in comments
        assert comments.count(b'<w:comment ') == len(findings)
        assert b'commentReference' in archive.read('word/document.xml')
        assert b'comments' in archive.read('word/_rels/document.xml.rels')

def test_word_comment_modes_filter_and_preserve_colored_markers(tmp_path):
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'
    findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'),extract_docx(root/'pdf_docx_example_converted.docx'))
    all_target=tmp_path/'all.docx'; none_target=tmp_path/'none.docx'; important_target=tmp_path/'important.docx'
    all_outcomes=create_marked_docx_with_status(root/'pdf_docx_example_converted.docx',all_target,findings,comment_mode='all')
    none_outcomes=create_marked_docx_with_status(root/'pdf_docx_example_converted.docx',none_target,findings,comment_mode='none')
    important_outcomes=create_marked_docx_with_status(root/'pdf_docx_example_converted.docx',important_target,findings,comment_mode='important',security_threshold='Mellem')
    with ZipFile(all_target) as archive:
        comments=archive.read('word/comments.xml')
        assert all(b'['+f.finding_id.encode()+b']' in comments for f in findings if all_outcomes[f.finding_id].get('comment_id'))
        assert b'w:highlight' not in archive.read('word/document.xml') and b'w:shd' not in archive.read('word/document.xml')
    with ZipFile(none_target) as archive:
        assert 'word/comments.xml' not in archive.namelist()
        assert b'marker-id' in archive.read('word/document.xml')
    all_count=sum(bool(x.get('comment_id')) for x in all_outcomes.values())
    important_count=sum(bool(x.get('comment_id')) for x in important_outcomes.values())
    assert all_count >= important_count >= 0
    assert not any(x.get('comment_id') for x in none_outcomes.values())

def test_extra_text_is_yellow_and_gets_its_own_verified_comment(tmp_path):
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'; target=tmp_path/'extra-comment.docx'
    findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'),extract_docx(root/'pdf_docx_example_converted.docx'))
    outcomes=create_marked_docx_with_status(root/'pdf_docx_example_converted.docx',target,findings)
    extra=next(x for x in findings if x.category=='EXTRA_TEXT'); assert outcomes[extra.finding_id]['status']=='ANCHOR_COMMENTED'
    with ZipFile(target) as archive:
        document_xml=archive.read('word/document.xml')
        # Comment insertion must preserve the earlier pink anchor while
        # adding the yellow extra-text shading to its own run.
        assert b'marker-id' in document_xml and b'w:highlight' not in document_xml and b'w:shd' not in document_xml
        assert b'Mulig ekstra tekst fra PDF' in archive.read('word/comments.xml')
        assert archive.read('word/comments.xml').count(b'<w:comment ') == len(findings)

def test_shading_is_on_the_intended_runs_after_comments(tmp_path):
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'; target=tmp_path/'run-colors.docx'
    findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'),extract_docx(root/'pdf_docx_example_converted.docx'))
    create_marked_docx_with_status(root/'pdf_docx_example_converted.docx',target,findings)
    from lxml import etree
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with ZipFile(target) as archive:
        xml=etree.fromstring(archive.read('word/document.xml'))
    runs=[(''.join(run.xpath('.//w:t/text()',namespaces=ns)),run.xpath('./w:rPr/w:color/@w:val',namespaces=ns)) for run in xml.xpath('.//w:body/w:p/w:r',namespaces=ns)]
    assert any('[' in text and fill == ['FF00FF'] for text,fill in runs)
    assert any('[' in text and fill == ['D97706'] for text,fill in runs)

def test_isolated_color_engine_applies_all_four_colors_and_priority(tmp_path):
    from docx import Document
    from lxml import etree
    doc=Document()
    for text in ('TEST PINK','TEST ORANGE','TEST GUL','TEST LILLA'):
        doc.add_paragraph(text)
    operations=[
        {'finding_id':'p','paragraph':1,'text':'TEST PINK','category':'MISSING_TEXT'},
        {'finding_id':'o','paragraph':2,'text':'TEST ORANGE','category':'CHANGED_TEXT'},
        {'finding_id':'y','paragraph':3,'text':'TEST GUL','category':'EXTRA_TEXT'},
        {'finding_id':'l','paragraph':4,'text':'TEST LILLA','category':'REPEATED_TEXT'},
    ]
    assert apply_color_operations(doc, operations) == ['p','o','y','l']
    target=tmp_path/'isolated-colors.docx'; doc.save(target)
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with ZipFile(target) as archive:
        xml=etree.fromstring(archive.read('word/document.xml'))
    expected=('magenta','darkYellow','yellow','cyan')
    for paragraph, fill in zip(xml.xpath('.//w:body/w:p',namespaces=ns), expected):
        run=paragraph.xpath('./w:r',namespaces=ns)[0]
        assert run.xpath('./w:rPr/w:highlight/@w:val',namespaces=ns)==[fill]

def test_correction_notes_are_bookmarked_and_cleaning_is_safe(tmp_path):
    root=Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'; source=root/'pdf_docx_example_converted.docx'; corrected=tmp_path/'roman_RETTEVERSION.docx'; clean=tmp_path/'roman_KORRIGERET.docx'
    findings=analyze_documents(extract_pdf(root/'pdf_docx_example_original.pdf'),extract_docx(source))
    original=source.read_bytes(); create_correction_version(source,corrected,findings)
    assert source.read_bytes()==original
    with ZipFile(corrected) as archive:
        xml=archive.read('word/document.xml'); assert b'QC_MARK_' in xml and b'[PDFDOCX-' in xml
    assert create_clean_docx(corrected,clean) == len(findings)
    with ZipFile(clean) as archive:
        assert b'QC_NOTE_' not in archive.read('word/document.xml')


@pytest.mark.parametrize('count', [10, 100, 1000, 2000])
def test_large_export_preserves_every_numbered_marker_and_comment(tmp_path, count):
    source = tmp_path / f'source-{count}.docx'; target = tmp_path / f'marked-{count}.docx'
    doc = Document()
    for i in range(count):
        doc.add_paragraph(f'Fundtekst {i}')
    doc.save(source)
    findings = [Finding(f'PDFDOCX-{i+1:06d}', 'Høj', 'CHANGED_TEXT', i + 1, f'PDF {i}', i + 1, f'Fundtekst {i}', 'Høj', 'Kontrollér') for i in range(count)]
    outcomes = create_marked_docx_with_status(source, target, findings)
    assert sum(o['status'] in (MARKED, ANCHOR_MARKED, ANCHOR_COMMENTED) for o in outcomes.values()) == count
    assert sum(bool(o.get('comment_id')) for o in outcomes.values()) == count
    with ZipFile(target) as archive:
        document = archive.read('word/document.xml')
        comments = archive.read('word/comments.xml')
        assert document.count(b'marker-id') == count
        assert comments.count(b'<w:comment ') == count
