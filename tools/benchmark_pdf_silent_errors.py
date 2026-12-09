import json, os, sys, time, multiprocessing
from pathlib import Path
import psutil
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from textmarker.pdf_silent_errors import diagnose_pdf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def make(path, pages):
    c = canvas.Canvas(str(path), pagesize=A4)
    for i in range(pages):
        c.drawString(60, 760, f"Kapitel {i+1}. " + ("Dette er syntetisk romanlignende tekst. " * 18)); c.showPage()
    c.save()

def worker(path, queue):
    started=time.perf_counter(); result=diagnose_pdf(path); queue.put({"diagnosis_ms":round((time.perf_counter()-started)*1000,2),"findings":len(result.findings),"status":result.status})

def measure(path):
    queue=multiprocessing.Queue(); child=multiprocessing.Process(target=worker,args=(path,queue)); child.start(); proc=psutil.Process(child.pid); peak=0; before=0
    while child.is_alive():
        try:
            rss=proc.memory_info().rss; before=before or rss; peak=max(peak,rss)
        except psutil.NoSuchProcess: break
        time.sleep(.01)
    child.join(); payload=queue.get() if not queue.empty() else {"status":"failed","findings":0,"diagnosis_ms":0}
    payload.update({"rss_before_bytes":before,"peak_rss_bytes":peak,"rss_after_bytes":peak}); return payload

def main():
    root = Path(__file__).parents[1] / "tests" / "fixtures" / "pdf_silent_errors" / "bench"; root.mkdir(parents=True, exist_ok=True)
    rows=[]
    for pages in (10, 100, 300, 500):
        path=root/f"novel_{pages}.pdf"; make(path,pages); row=measure(path); row.update({"pages":pages,"file_bytes":path.stat().st_size}); rows.append(row)
    out=root/"benchmark.json"; out.write_text(json.dumps({"python":sys.version,"rows":rows},indent=2)+"\n",encoding="utf-8"); print(out); print(json.dumps(rows,indent=2))
if __name__ == "__main__": main()
