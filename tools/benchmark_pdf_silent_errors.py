import json, os, sys, time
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

def main():
    root = Path(__file__).parents[1] / "tests" / "fixtures" / "pdf_silent_errors" / "bench"; root.mkdir(parents=True, exist_ok=True)
    p = psutil.Process(os.getpid()); rows=[]
    for pages in (10, 100, 300, 500):
        path=root/f"novel_{pages}.pdf"; make(path,pages); before=p.memory_info().rss; started=time.perf_counter(); result=diagnose_pdf(path); elapsed=(time.perf_counter()-started)*1000; peak=p.memory_info().rss
        rows.append({"pages":pages,"file_bytes":path.stat().st_size,"diagnosis_ms":round(elapsed,2),"rss_before_bytes":before,"rss_after_bytes":peak,"findings":len(result.findings),"status":result.status})
    out=root/"benchmark.json"; out.write_text(json.dumps({"python":sys.version,"rows":rows},indent=2)+"\n",encoding="utf-8"); print(out); print(json.dumps(rows,indent=2))
if __name__ == "__main__": main()
