"""Paragraph-level formatting diagnosis and external HTML control report."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
from zipfile import ZipFile
from lxml import etree

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; q=lambda n:f'{{{W}}}{n}'

@dataclass(frozen=True)
class ParagraphDiagnosis:
    paragraph_id: str
    paragraph_index: int
    pdf_pages: tuple[int, ...]
    text: str
    style: str
    left_indent_twips: int
    right_indent_twips: int
    first_line_twips: int
    effective_width_twips: int | None
    category: str = 'FORMATTING_DIAGNOSTIC'

def diagnose_paragraphs(docx_path, alignments=(), page_width_twips=9360):
    with ZipFile(docx_path) as z: root=etree.fromstring(z.read('word/document.xml'))
    pages={}
    for a in alignments:
        if not a.docx: continue
        nums=[]
        for unit in a.pdf.unit_ids if a.pdf else ():
            if '-p' in unit:
                try: nums.append(int(unit.split('-p')[1].split('-')[0]))
                except ValueError: pass
        for unit in a.docx.unit_ids: pages.setdefault(unit,set()).update(nums)
    result=[]
    for index,p in enumerate(root.xpath('.//w:body//w:p',namespaces={'w':W}),1):
        ppr=p.find(q('pPr')); ind=ppr.find(q('ind')) if ppr is not None else None
        def val(name):
            try: return int(ind.get(q(name),'0')) if ind is not None else 0
            except ValueError: return 0
        right,left,first=val('right'),val('left'),val('firstLine')-val('hanging')
        if not right and not left and not first: continue
        style=ppr.find(q('pStyle')).get(q('val')) if ppr is not None and ppr.find(q('pStyle')) is not None else ''
        text=''.join(p.xpath('.//w:t/text()',namespaces={'w':W}))
        pid=f'body-p{index}-p{index}'
        result.append(ParagraphDiagnosis(pid,index,tuple(sorted(pages.get(pid,()))),text,style,left,right,first,page_width_twips-left-right))
    return tuple(result)

def write_html_report(findings, destination):
    destination=Path(destination); groups={}
    for f in findings: groups.setdefault(f.pdf_pages or ('Ukendt',),[]).append(f)
    rows=[]
    for page,items in groups.items():
        rows.append(f'<h2>PDF-side {escape(", ".join(map(str,page)))}</h2><table><tr><th>DOCX-afsnit</th><th>Tekst</th><th>Format</th><th>Effektiv bredde</th></tr>')
        for f in items: rows.append(f'<tr><td>{f.paragraph_index}</td><td>{escape(f.text)}</td><td>højre={f.right_indent_twips} twips; venstre={f.left_indent_twips}; førstelinje={f.first_line_twips}</td><td>{f.effective_width_twips or "ukendt"} twips</td></tr>')
        rows.append('</table>')
    destination.write_text('<html><meta charset="utf-8"><style>body{font-family:Segoe UI}table{border-collapse:collapse}td,th{border:1px solid #aaa;padding:6px;vertical-align:top}</style><h1>Afsnitsbaseret formateringsdiagnose</h1>'+''.join(rows)+'</html>',encoding='utf-8')
