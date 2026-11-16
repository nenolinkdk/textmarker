import csv, html
from pathlib import Path
from .models import REPORT_FIELDS

def export_csv(findings, path):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=REPORT_FIELDS); writer.writeheader(); writer.writerows(item.as_dict() for item in findings)

def export_html(findings,path,pdf_name='',docx_name=''):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    cells=[]
    for item in findings:
        data=item.as_dict(); cells.append('<tr>'+''.join('<td>'+html.escape(str(data[field] if data[field] is not None else ''))+'</td>' for field in REPORT_FIELDS)+'</tr>')
    header=''.join('<th>'+html.escape(field)+'</th>' for field in REPORT_FIELDS)
    path.write_text("<!doctype html><meta charset='utf-8'><title>PDF–DOCX Quality Checker</title><h1>PDF–DOCX kontrol</h1><p>"+html.escape(pdf_name)+' → '+html.escape(docx_name)+"</p><table><thead><tr>"+header+'</tr></thead><tbody>'+''.join(cells)+'</tbody></table>',encoding='utf-8')
