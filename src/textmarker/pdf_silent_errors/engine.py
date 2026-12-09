import re, time, hashlib
from pathlib import Path
from difflib import SequenceMatcher
from .models import DiagnosisResult, Finding, FindingCategory as C, Severity as S
from .parsers import extract_primary, extract_secondary

STATES = ("IDLE", "VALIDATING", "PRIMARY_EXTRACTION", "SECONDARY_EXTRACTION", "COMPARING", "CLASSIFYING", "COMPLETE", "FAILED", "CANCELLED")

def _finding(category, page, severity, evidence, rationale, primary="", secondary=""):
    key = "|".join((category.value, str(page), evidence, primary, secondary))
    return Finding("PDFSE-" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:12].upper(), page, category, severity, evidence, rationale, primary, secondary)

def diagnose_pdf(path, cancel=None, progress=None):
    started = time.perf_counter(); path = Path(path)
    result = DiagnosisResult(str(path), {"primary": "", "secondary": ""})
    def state(name, current=0, total=0):
        result.state_history.append(name)
        if progress: progress(name, current, total)
    try:
        if not path.is_file() or path.suffix.lower() != ".pdf": raise ValueError("Input skal være en eksisterende PDF-fil")
        state("VALIDATING")
        if cancel and cancel(): result.status = "cancelled"; state("CANCELLED"); return result
        state("PRIMARY_EXTRACTION")
        primary, pv = extract_primary(path); result.parser_names["primary"] = pv
        state("SECONDARY_EXTRACTION", len(primary), len(primary))
        if cancel and cancel(): result.status = "cancelled"; state("CANCELLED"); return result
        secondary, sv = extract_secondary(path); result.parser_names["secondary"] = sv
        result.page_count = len(primary); result.analyzed_pages = min(len(primary), len(secondary))
        state("COMPARING", 0, result.analyzed_pages)
        if len(primary) != len(secondary):
            result.findings.append(_finding(C.PAGE_COUNT_MISMATCH, None, S.ERROR, f"{len(primary)} mod {len(secondary)} sider", "Parserne rapporterer forskelligt sideantal."))
        state("CLASSIFYING", 0, result.analyzed_pages)
        for i in range(result.analyzed_pages):
            if cancel and cancel(): result.status = "cancelled"; state("CANCELLED"); return result
            a, b = primary[i], secondary[i]
            if not a.normalized_text and not b.normalized_text:
                if not a.has_images: result.findings.append(_finding(C.EMPTY_TEXT_LAYER, i+1, S.WARNING, "Begge udtræk er tomme", "Siden har intet udtrukket tekstlag; det er ikke i sig selv bevis på OCR-behov."))
            elif not a.normalized_text or not b.normalized_text:
                result.findings.append(_finding(C.PARSER_DISAGREEMENT, i+1, S.WARNING, "Én parser er tom", "Parseruenighed kræver manuel kontrol og klassificeres ikke automatisk som dokumentfejl.", a.raw_text[:300], b.raw_text[:300]))
            ratio = SequenceMatcher(None, a.normalized_text, b.normalized_text, autojunk=False).ratio()
            if a.normalized_text and b.normalized_text and ratio < .75:
                result.findings.append(_finding(C.PARSER_DISAGREEMENT, i+1, S.WARNING, f"Tekstlig lighed {ratio:.3f}", "De uafhængige udtræk afviger væsentligt.", a.raw_text[:300], b.raw_text[:300]))
            for text in (a.raw_text, b.raw_text):
                if "�" in text or any(unic in text for unic in ("\\x00", "\\ufffd")):
                    result.findings.append(_finding(C.UNICODE_ANOMALY, i+1, S.WARNING, "Erstatningstegn eller NUL-tegn", "Teksten indeholder et tegn, der kan indikere forkert font-/Unicode-afkodning.")); break
            if any(x in a.raw_text for x in ("ﬁ", "ﬂ", "ﬀ", "ﬃ", "ﬄ")) != any(x in b.raw_text for x in ("ﬁ", "ﬂ", "ﬀ", "ﬃ", "ﬄ")):
                result.findings.append(_finding(C.LIGATURE_ANOMALY, i+1, S.WARNING, "Ligaturer håndteres forskelligt", "Parserne er ikke enige om ligaturtegn."))
            if re.search(r"\w-\s*$", a.raw_text, re.M): result.findings.append(_finding(C.HYPHENATION_RISK, i+1, S.INFO, "Linje slutter med orddeling", "Orddeling kan ændre sammenligning af rå tekst."))
            if a.word_count < 5 and a.has_images: result.findings.append(_finding(C.LOW_TEXT_DENSITY, i+1, S.WARNING, f"{a.word_count} ord og billeder registreret", "Lav tekstmængde på en billedrig side er et signal til manuel kontrol."))
            if a.normalized_text and a.normalized_text.count(" ") > 3 and len(set(a.normalized_text.split())) < len(a.normalized_text.split()) * .6:
                result.findings.append(_finding(C.POSSIBLE_DUPLICATE_TEXT, i+1, S.WARNING, "Usædvanligt høj ordgentagelse", "Gentagelser kan skyldes dobbelt tekstlag eller legitim tekst; kontrollér layoutet."))
            if a.raw_text.count("\n") >= 3 and len(a.normalized_text) < 40:
                result.findings.append(_finding(C.READING_ORDER_RISK, i+1, S.INFO, "Flere tekstlinjer med lav samlet tekstmængde", "Tekstblokke kan være udtrukket i en anden rækkefølge."))
            if a.has_images and not a.normalized_text: result.findings.append(_finding(C.POSSIBLE_OCR_REQUIRED, i+1, S.INFO, "Billedside uden udtrukket tekst", "OCR kan være relevant, men tom tekst er ikke i sig selv bevis på OCR-behov."))
            if a.normalized_text and a.normalized_text[:40] == b.normalized_text[:40] and i > 0:
                prev = primary[i-1].normalized_text
                if prev and prev[:40] == a.normalized_text[:40]: result.findings.append(_finding(C.REPEATED_HEADER_FOOTER, i+1, S.INFO, "Gentaget tekst i sidestart", "Gentagne sidehoveder eller sidefødder bør kontrolleres manuelt."))
        result.analyzed_pages = min(len(primary), len(secondary)); result.parser_disagreement_pages = len({f.page_number for f in result.findings if f.category == C.PARSER_DISAGREEMENT})
        result.text_layer_problem_pages = len({f.page_number for f in result.findings if f.category in (C.EMPTY_TEXT_LAYER, C.LOW_TEXT_DENSITY)})
        result.status = "complete"; state("COMPLETE")
    except Exception as exc:
        result.status = "failed"; result.errors.append(str(exc)); result.findings.append(_finding(C.PARSER_ERROR, None, S.ERROR, str(exc), "Parserfejl er eksplicit rapporteret og behandles ikke som et tomt succesfuldt udtræk.")); state("FAILED")
    finally: result.duration_ms = (time.perf_counter() - started) * 1000
    return result
