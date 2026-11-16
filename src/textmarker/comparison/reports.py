from __future__ import annotations
import csv, html
from pathlib import Path
from .engine import ComparisonSummary

FIELDS=('status','identity','file_a_value','file_b_value','changed_fields','warnings')

def _values(values):
    return '\n'.join(f'{key}: {values[key]}' for key in sorted(values)) if values else '—'
def _row(result):
    return {'status':str(result.status.value if hasattr(result.status,'value') else result.status),'identity':' | '.join(result.key),'file_a_value':_values(result.values_a),'file_b_value':_values(result.values_b),'changed_fields':';'.join(result.changed_fields),'warnings':';'.join(result.warnings)}

def export_csv_report(summary: ComparisonSummary, destination: str|Path) -> Path:
    destination=Path(destination)
    if destination.exists(): raise FileExistsError(destination)
    with destination.open('w',encoding='utf-8-sig',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=FIELDS); writer.writeheader(); writer.writerows(_row(result) for result in summary.results)
    return destination

def export_html_report(summary: ComparisonSummary, destination: str|Path, file_a: str, file_b: str) -> Path:
    destination=Path(destination)
    if destination.exists(): raise FileExistsError(destination)
    cells=[]
    for result in summary.results:
        row=_row(result); status=row['status']; css=status.lower(); cells.append('<tr class="'+css+'">'+''.join(f'<td>{html.escape(row[field])}</td>' for field in FIELDS)+'</tr>')
    body=f'''<!doctype html><meta charset="utf-8"><title>Filsammenligning</title><style>body{{font:16px system-ui;max-width:1200px;margin:2rem auto;color:#202020}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #bbb;padding:.4rem;vertical-align:top;white-space:pre-wrap}}.added{{background:#dcefdc}}.removed{{background:#f4d6d6}}.modified{{background:#f6d6ad}}.ambiguous{{background:#fff0b8}}.unchanged{{background:#f5f5f5}}</style><h1>Filsammenligning</h1><p>Fil A (reference): {html.escape(str(file_a))}<br>Fil B (ny version): {html.escape(str(file_b))}</p><p>ADDED: {summary.added} · REMOVED: {summary.removed} · MODIFIED: {summary.modified} · UNCHANGED: {summary.unchanged} · AMBIGUOUS: {summary.ambiguous}</p><p>Grøn = tilføjet, rød = fjernet, orange = ændret, neutral = uændret, gul = kræver kontrol.</p><table><thead><tr>{''.join(f'<th>{html.escape(field)}</th>' for field in FIELDS)}</tr></thead><tbody>{''.join(cells)}</tbody></table>'''
    destination.write_text(body,encoding='utf-8'); return destination
