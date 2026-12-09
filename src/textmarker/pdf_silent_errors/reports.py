import csv, html, os, tempfile
from pathlib import Path
from dataclasses import asdict

def _atomic(path, data, binary=False):
    path=Path(path); fd,tmp=tempfile.mkstemp(prefix=path.stem+".",suffix=path.suffix,dir=path.parent)
    try:
        with os.fdopen(fd,"wb" if binary else "w",encoding=None if binary else "utf-8-sig",newline="" if not binary else None) as f: f.write(data)
        os.replace(tmp,path)
    except Exception:
        try: os.unlink(tmp)
        except OSError: pass
        raise

def export_csv(result, path):
    fields=["finding_id","page_number","category","severity","evidence","rationale","primary_excerpt","secondary_excerpt","manual_check"]
    import io; s=io.StringIO(newline=""); w=csv.DictWriter(s,fieldnames=fields); w.writeheader()
    for f in result.findings:
        d=asdict(f); d["category"]=f.category.value; d["severity"]=f.severity.value; w.writerow({k:d[k] for k in fields})
    _atomic(path,s.getvalue())

def export_html(result,path):
    esc=lambda x: html.escape(str(x if x is not None else ""))
    rows="".join(f"<tr><td>{esc(f.finding_id)}</td><td>{esc(f.page_number)}</td><td>{esc(f.category.value)}</td><td>{esc(f.severity.value)}</td><td>{esc(f.evidence)}</td><td>{esc(f.manual_check)}</td></tr>" for f in result.findings)
    body=f"<h1>PDF Silent Error Detection</h1><p>Status: {esc(result.status)} · Sider: {result.page_count} · Analyseret: {result.analyzed_pages} · Tid: {result.duration_ms:.1f} ms</p><p>Ingen registrerede problemer betyder kun, at ingen af de implementerede kontroller fandt et signal. Det er ikke en garanti for fejlfri tekst.</p><table><thead><tr><th>Fund-ID</th><th>Side</th><th>Kategori</th><th>Alvorlighed</th><th>Evidens</th><th>Anbefaling</th></tr></thead><tbody>{rows}</tbody></table>"
    _atomic(path,"<!doctype html><meta charset='utf-8'><style>body{font-family:sans-serif}table{border-collapse:collapse}td,th{border:1px solid #aaa;padding:.35rem}</style>"+body)
