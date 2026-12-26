"""Controlled E.9B paragraph-format normalization (no text mutation)."""
from dataclasses import dataclass
from pathlib import Path
from shutil import copy2
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import NamedTemporaryFile
from hashlib import sha256
from lxml import etree

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda n:f'{{{W}}}{n}'

@dataclass(frozen=True)
class FormattingFinding:
    paragraph_index: int
    style: str
    right_indent_twips: int
    excerpt: str
    expected_right_indent_twips: int = 0

@dataclass(frozen=True)
class NormalizationResult:
    output: Path
    findings: tuple[FormattingFinding, ...]
    changed: int
    source_sha256: str
    output_text_equal: bool

def _digest(path): return sha256(Path(path).read_bytes()).hexdigest()

def _text(root):
    return ''.join(root.xpath('.//w:body//w:t/text()', namespaces={'w':W}))

def analyze_direct_right_indent(path):
    with ZipFile(path) as z: root=etree.fromstring(z.read('word/document.xml'))
    findings=[]
    for index,p in enumerate(root.xpath('.//w:body//w:p', namespaces={'w':W}),1):
        ppr=p.find(q('pPr')); ind=ppr.find(q('ind')) if ppr is not None else None
        right=ind.get(q('right')) if ind is not None else None
        if right is None: continue
        try: value=int(right)
        except ValueError: continue
        style=ppr.find(q('pStyle')).get(q('val')) if ppr is not None and ppr.find(q('pStyle')) is not None else ''
        excerpt=''.join(p.xpath('.//w:t/text()',namespaces={'w':W}))[:160]
        findings.append(FormattingFinding(index,style,value,excerpt,0))
    return tuple(findings)

def normalize_direct_right_indent(source, destination, paragraph_indices):
    source,destination=Path(source),Path(destination)
    if source.resolve()==destination.resolve(): raise ValueError('Originalfilen må ikke overskrives.')
    original_sha=_digest(source)
    with ZipFile(source) as z: before=etree.fromstring(z.read('word/document.xml')); names=z.namelist(); payload={n:z.read(n) for n in names}
    root=etree.fromstring(payload['word/document.xml']); changed=0
    wanted=set(paragraph_indices)
    for index,p in enumerate(root.xpath('.//w:body//w:p',namespaces={'w':W}),1):
        if index not in wanted: continue
        ppr=p.find(q('pPr')); ind=ppr.find(q('ind')) if ppr is not None else None
        if ind is None or ind.get(q('right')) is None: continue
        del ind.attrib[q('right')]; changed+=1
        if not ind.attrib: ppr.remove(ind)
    payload['word/document.xml']=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone='yes')
    tmp=NamedTemporaryFile(delete=False,suffix='.docx',dir=str(destination.parent)); tmp.close()
    with ZipFile(tmp.name,'w',ZIP_DEFLATED) as out:
        for name,data in payload.items(): out.writestr(name,data)
    Path(tmp.name).replace(destination)
    with ZipFile(destination) as z: after=etree.fromstring(z.read('word/document.xml'))
    return NormalizationResult(destination, analyze_direct_right_indent(source), changed, original_sha, _text(before)==_text(after))
