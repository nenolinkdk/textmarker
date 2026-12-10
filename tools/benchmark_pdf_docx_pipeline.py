"""Measure the existing PDF-DOCX pipeline on synthetic documents."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from textmarker.pdf_docx_checker.extract import extract_pdf, extract_docx
from textmarker.pdf_docx_checker.analyzer import analyze_documents
from docx import Document

ROOT=Path(__file__).parents[1]/"tests/fixtures/pdf_silent_errors/bench"
def timed(fn,*args):
    t=time.perf_counter(); value=fn(*args); return value,(time.perf_counter()-t)*1000
def make_docx(path,pages):
    d=Document()
    for i in range(pages): d.add_paragraph(f"Kapitel {i+1}. Dette er syntetisk romanlignende tekst. "*8)
    d.save(path)
def main():
    rows=[]
    for pages in (10,100,300,500):
        pdf=ROOT/f"novel_{pages}.pdf"; docx=ROOT/f"pipeline_{pages}.docx"; make_docx(docx,pages)
        p,tp=timed(extract_pdf,pdf); d,td=timed(extract_docx,docx); findings,ta=timed(analyze_documents,p,d)
        rows.append({"pages":pages,"pdf_extract_ms":round(tp,2),"docx_extract_ms":round(td,2),"comparison_and_classification_ms":round(ta,2),"total_ms":round(tp+td+ta,2),"findings":len(findings)})
    out=ROOT/"pipeline_benchmark.json"; out.write_text(json.dumps({"method":"time.perf_counter around existing pure functions","rows":rows},indent=2)+"\n",encoding="utf8"); print(out); print(json.dumps(rows,indent=2))
if __name__=="__main__": main()
