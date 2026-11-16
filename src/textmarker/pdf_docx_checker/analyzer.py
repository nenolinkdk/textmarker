from difflib import SequenceMatcher
import hashlib
from .models import Finding
from .text import normalize

def _id(n, category, page, para):
    raw=f"{category}|{page}|{para}|{n}".encode(); return "PDFDOCX-"+hashlib.sha1(raw).hexdigest()[:10].upper()

def analyze_documents(pdf, docx):
    p=[normalize(x.text) for x in pdf.segments]; d=[normalize(x.text) for x in docx.segments]; findings=[]; serial=0
    def add(category, pi, di, pe, de, confidence="Høj", severity="Advarsel", action="Kontrollér manuelt"):
        nonlocal serial; serial += 1
        findings.append(Finding(_id(serial,category,pdf.segments[pi].location if pi is not None else None,docx.segments[di].location if di is not None else None),severity,category,pdf.segments[pi].location if pi is not None else None,pe,docx.segments[di].location if di is not None else None,de,confidence,action))
    if p == d: return findings
    sm=SequenceMatcher(a=p,b=d,autojunk=False)
    for tag, i1,i2,j1,j2 in sm.get_opcodes():
        if tag == "equal": continue
        pe=" ".join(pdf.segments[i].text for i in range(i1,i2)); de=" ".join(docx.segments[j].text for j in range(j1,j2))
        pi=i1 if i1 < len(p) else None; di=j1 if j1 < len(d) else None
        if tag == "delete": add("MISSING_TEXT",pi,di,pe,"", "Høj")
        elif tag == "insert": add("EXTRA_TEXT",pi,di,"",de,"Høj")
        else: add("CHANGED_TEXT",pi,di,pe,de,"Mellem")
    seen={}
    for i, value in enumerate(d):
        if len(value) > 20 and value in seen: add("REPEATED_TEXT",None,i,"",docx.segments[i].text,"Høj","Advarsel","Kontrollér om afsnittet er gentaget")
        seen[value]=i
    return findings
