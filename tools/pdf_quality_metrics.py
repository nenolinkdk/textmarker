"""Deterministic CER/WER helpers and fixture measurement report."""
from pathlib import Path
import json, re, sys
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from textmarker.pdf_silent_errors.parsers import extract_primary, extract_secondary, normalize

def levenshtein(a, b):
    row=list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        new=[i]
        for j, y in enumerate(b, 1): new.append(min(new[-1]+1, row[j]+1, row[j-1]+(x != y)))
        row=new
    return row[-1]

def error_rate(reference, actual, words=False):
    ref = re.findall(r"\S+", reference) if words else list(reference)
    got = re.findall(r"\S+", actual) if words else list(actual)
    return levenshtein(ref, got) / max(1, len(ref))

def main():
    root=Path(__file__).parents[1] / "tests/fixtures/pdf_silent_errors"; path=root/"PDF01_plain_novel.pdf"
    # This is the exact deterministic text formula used by the fixture generator.
    reference=" ".join(f"Romantekst {n}. Kapitel {n}. Dette er kendt romantekst med dialog: ‘Bonjour, säger han.’ Æ ø å ß é. Dette afsnit gentages ikke og er kun testdata." for n in (1,2))
    rows=[]
    for label, extractor in (("PyMuPDF",extract_primary),("pypdf",extract_secondary)):
        pages, version=extractor(path); raw=" ".join(p.raw_text for p in pages); norm=normalize(raw)
        rows.append({"parser":label,"version":version,"raw_CER":error_rate(reference,raw),"raw_WER":error_rate(reference,raw,True),"normalized_CER":error_rate(normalize(reference),norm),"normalized_WER":error_rate(normalize(reference),norm,True)})
    out=root/"cer_wer.json"; out.write_text(json.dumps({"tokenization":"Unicode non-whitespace tokens via re\\S+; characters are Python Unicode code points","empty_reference":"rate denominator is max(1, len(reference)); empty reference with non-empty output is one error","rows":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf8"); print(out); print(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__ == "__main__": main()
