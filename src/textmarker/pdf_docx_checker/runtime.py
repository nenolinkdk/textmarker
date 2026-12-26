"""Authoritative E.7 runtime pipeline."""
from dataclasses import dataclass
from .structured_document import extract_structured_pdf, extract_structured_docx
from .sequential_alignment import align_documents
from .text_integrity import analyze_text_integrity
from .structural_integrity import analyze_structural_integrity, build_correction_plan
from .projection import project_findings
from .position_resolver import resolve_text_span, resolve_boundary
from .models import Finding
import re
from .structured_document import TextBoundary
MOTOR_VERSION = 'E.7-runtime-cutover'

@dataclass(frozen=True)
class RuntimeAnalysis:
    pdf: object; docx: object; alignments: tuple; text_findings: tuple
    structural_findings: tuple; diagnostics: tuple; projections: tuple
    positions: dict; display_findings: tuple

def _display(text_findings, structural_findings):
    result=[]
    for f in text_findings:
        p=int(f.docx_position[0].split('-p')[-1]) if f.docx_position else None
        result.append(Finding(f.finding_id,'Høj',f.category,None,f.pdf_text,p,f.docx_text,f.confidence,f.rationale))
    for f in structural_findings:
        p=None
        if f.docx_boundary_id and '-p' in f.docx_boundary_id:
            try: p=int(f.docx_boundary_id.split('-p')[1].split('-')[0])
            except ValueError: pass
        result.append(Finding(f.finding_id,'Høj',f.category,None,'',p,'',f.confidence,f.rationale))
    return tuple(result)

def analyze_runtime(pdf_path, docx_path, cancel=None, progress=None):
    def step(label, value):
        if progress: progress(label, value)
        if cancel and cancel(): raise InterruptedError('Analyse annulleret.')
    step('Indlæser PDF…',10); pdf=extract_structured_pdf(pdf_path)
    step('Indlæser Word-dokument…',25); docx=extract_structured_docx(docx_path)
    step('Alignerer dokumenter…',45); alignments=align_documents(pdf,docx)
    step('Analyserer tekstindhold…',60); text,td=analyze_text_integrity(alignments)
    step('Analyserer tekstgrænser…',72); structural,sd=analyze_structural_integrity(alignments)
    plan=build_correction_plan(structural); projections=project_findings(text,structural,plan.operations)
    positions={}
    for f in text:
        if not f.docx_position: continue
        p=next((x for x in docx.paragraphs if x.paragraph_id==f.docx_position[0]),None); value=f.docx_text
        start=p.raw.find(value) if p and value else -1
        if p and start>=0: positions[f.finding_id]=resolve_text_span(docx_path,docx,p.paragraph_id,start,start+len(value),value)
    for f in structural:
        p=next((x for x in docx.paragraphs if any(b.boundary_id==f.docx_boundary_id for b in x.boundaries)),None)
        b=next((x for x in p.boundaries if x.boundary_id==f.docx_boundary_id),None) if p else None
        if p is None and f.docx_boundary_id is None:
            alignment=next((x for x in alignments if x.alignment_id==f.alignment_id),None)
            if alignment and alignment.docx and alignment.docx.unit_ids:
                p=next((x for x in docx.paragraphs if x.paragraph_id==alignment.docx.unit_ids[0]),None)
                if p:
                    words=list(re.finditer(r'\S+',p.raw)); index=min(max(f.token_position-1,0),len(words)-1) if words else 0
                    offset=words[index].end() if words else 0
                    b=TextBoundary(f'{p.paragraph_id}-inferred-{f.token_position}','line',offset,offset,f.token_position,False,True,classification='INTENTIONAL_BREAK',classification_evidence=('alignment-boundary-position',))
        if p and b: positions[f.finding_id]=resolve_boundary(docx_path,docx,p.paragraph_id,b)
    step('Resultater klar…',95)
    diagnostics=[]
    for d in td:
        diagnostics.append((d.alignment_id, d.reason))
    for d in sd:
        diagnostics.append(d if isinstance(d, tuple) else (d.alignment_id, d.reason))
    return RuntimeAnalysis(pdf,docx,alignments,text,structural,tuple(diagnostics),projections,positions,_display(text,structural))
