import csv, html
from pathlib import Path
from .models import REPORT_FIELDS
MARKING_FIELDS=('marking_status','marking_color','marking_location','marking_reason','marker','marker_color')

def export_csv(findings, path, statuses=None):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        fields=REPORT_FIELDS+MARKING_FIELDS; writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader()
        for item in findings:
            row=item.as_dict(); outcome=statuses.get(item.finding_id,{}) if statuses else {}; row.update({'marking_status':outcome.get('status',''),'marking_color':outcome.get('color',''),'marking_location':outcome.get('location',''),'marking_reason':outcome.get('reason',''),'marker':outcome.get('marker',''),'marker_color':outcome.get('marker_color','')}); writer.writerow({field:row.get(field,'') for field in fields})

def export_html(findings,path,pdf_name='',docx_name='',statuses=None):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    cells=[]
    for item in findings:
        data=item.as_dict(); outcome=statuses.get(item.finding_id,{}) if statuses else {}; data.update({'marking_status':outcome.get('status',''),'marking_color':outcome.get('color',''),'marking_location':outcome.get('location',''),'marking_reason':outcome.get('reason',''),'marker':outcome.get('marker',''),'marker_color':outcome.get('marker_color','')}); cells.append('<tr>'+''.join('<td>'+html.escape(str(data.get(field,'') if data.get(field) is not None else ''))+'</td>' for field in REPORT_FIELDS+MARKING_FIELDS)+'</tr>')
    header=''.join('<th>'+html.escape(field)+'</th>' for field in REPORT_FIELDS+MARKING_FIELDS)
    path.write_text("<!doctype html><meta charset='utf-8'><title>PDF–DOCX Quality Checker</title><h1>PDF–DOCX kontrol</h1><p>"+html.escape(pdf_name)+' → '+html.escape(docx_name)+"</p><table><thead><tr>"+header+'</tr></thead><tbody>'+''.join(cells)+'</tbody></table>',encoding='utf-8')

