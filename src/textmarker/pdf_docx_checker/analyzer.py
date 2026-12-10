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
        else:
            # A replacement can contain both a genuinely changed sentence and
            # a short PDF-only heading. Split PDF-only segments first so an
            # omitted heading is not hidden inside CHANGED_TEXT.
            # A large same-sized replacement is common for long PDF/DOCX
            # conversions. Comparing every PDF segment with every DOCX
            # segment is quadratic and made 500-page books appear hung. The
            # surrounding SequenceMatcher already established one replacement
            # block, so aligned comparison preserves the intended missing-vs-
            # changed distinction without an O(n²) nested ratio scan.
            if i2 - i1 == j2 - j1 and i2 - i1 > 32:
                missing_indices=[i for i in range(i1,i2) if SequenceMatcher(a=p[i],b=d[j1+i-i1]).ratio() < 0.55]
            else:
                missing_indices=[i for i in range(i1,i2) if (i2-i1>1 or j2-j1>1) and max((SequenceMatcher(a=p[i],b=d[j]).ratio() for j in range(j1,j2)),default=0.0) < 0.55]
            for missing_i in missing_indices:
                add("MISSING_TEXT",missing_i,di,pdf.segments[missing_i].text,de,"Høj")
            remaining=[i for i in range(i1,i2) if i not in missing_indices]
            if remaining:
                pe2=" ".join(pdf.segments[i].text for i in remaining)
                add("CHANGED_TEXT",remaining[0],di,pe2,de,"Mellem")
    seen={}
    for i, value in enumerate(d):
        if len(value) > 20 and value in seen: add("REPEATED_TEXT",None,i,"",docx.segments[i].text,"Høj","Advarsel","Kontrollér om afsnittet er gentaget")
        seen[value]=i
    return findings
