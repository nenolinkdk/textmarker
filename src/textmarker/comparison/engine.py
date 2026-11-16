from __future__ import annotations
import unicodedata
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from textmarker.terminology.csv_io import CANONICAL_FIELDS, preview_csv
from textmarker.multilingual.rule_packs import RulePackStore

class CompareStatus(str, Enum):
    ADDED='ADDED'; REMOVED='REMOVED'; MODIFIED='MODIFIED'; UNCHANGED='UNCHANGED'

@dataclass(frozen=True)
class ComparisonResult:
    file_type: str
    key: tuple[str,...]
    status: CompareStatus | str
    values_a: dict | None
    values_b: dict | None
    changed_fields: tuple[str,...] = ()
    warnings: tuple[str,...] = ()

@dataclass(frozen=True)
class ComparisonSummary:
    file_type: str
    results: tuple[ComparisonResult,...]
    added: int; removed: int; modified: int; unchanged: int; ambiguous: int; warnings: tuple[str,...]

def _norm(value: str) -> str:
    return unicodedata.normalize('NFC', str(value or '').strip()).casefold()

def _kind(headers: tuple[str,...], requested: str|None) -> str:
    if requested: return requested
    if set(CANONICAL_FIELDS).issubset(headers): return 'terminology'
    if {'rule_pack_id','rule_pack_version','rule_id','source_language','target_language','expression','category','severity','explanation','suggested_review','enabled'}.issubset(headers): return 'rules'
    if {'rule_id','expression','language','category','severity','color','explanation','suggestion','enabled'}.issubset(headers): return 'rules'
    if {'expression'}.issubset(headers): return 'wordlist'
    raise ValueError('CSV-typen kunne ikke identificeres ud fra schemaet')

def _identity(kind: str, row: dict, language: str|None) -> tuple[str,...]:
    if kind == 'rules':
        rid=_norm(row.get('rule_id'))
        if not rid: raise ValueError('Regel mangler et gyldigt rule_id')
        return ('rule',rid)
    lang=_norm(row.get('language') or language)
    term=_norm(row.get('term') or row.get('expression'))
    if not term: raise ValueError('Række mangler term eller expression')
    if not lang: raise ValueError('Sprog mangler; angiv language eller sammenligningskontekst')
    return (lang,term)

def _relevant(kind: str, row: dict) -> dict:
    if kind == 'terminology': return {field: row.get(field,'') for field in CANONICAL_FIELDS if field not in ('concept_id','term_id')}
    if kind == 'rules': return {key:value for key,value in row.items() if key not in ('rule_pack_id','rule_pack_version')}
    return {key:value for key,value in row.items() if key not in ('concept_id','term_id')}

def _load(path: str|Path, kind: str|None, language: str|None):
    preview=preview_csv(path); actual=_kind(preview.headers,kind); rows=[]; warnings=[]; seen={}
    for index,row in enumerate(preview.rows,2):
        key=_identity(actual,row,language)
        if key in seen:
            warnings.append(f'{Path(path).name}: tvetydig dublet i række {index} for {key}')
        seen.setdefault(key,[]).append(row)
    return actual,seen,warnings

def compare_csv_files(file_a: str|Path, file_b: str|Path, file_type: str|None=None, language: str|None=None) -> ComparisonSummary:
    kind_a,a,warn_a=_load(file_a,file_type,language); kind_b,b,warn_b=_load(file_b,file_type,language)
    if kind_a != kind_b: raise ValueError(f'Forskellige filtyper kan ikke sammenlignes: {kind_a} og {kind_b}')
    results=[]; warnings=warn_a+warn_b; ambiguous=0
    for key in sorted(set(a)|set(b)):
        aa=a.get(key,[]); bb=b.get(key,[]); row_a=aa[0] if aa else None; row_b=bb[0] if bb else None; row_warnings=[]
        if len(aa)>1 or len(bb)>1:
            row_warnings.append('Tvetydig identitet: flere kildeposter har samme normaliserede nøgle'); ambiguous += 1; warnings.extend(row_warnings)
        if row_a is None: status=CompareStatus.ADDED; changed=()
        elif row_b is None: status=CompareStatus.REMOVED; changed=()
        else:
            rel_a=_relevant(kind_a,row_a); rel_b=_relevant(kind_b,row_b); changed=tuple(sorted(field for field in set(rel_a)|set(rel_b) if _norm(rel_a.get(field)) != _norm(rel_b.get(field))))
            status=CompareStatus.MODIFIED if changed else CompareStatus.UNCHANGED
        results.append(ComparisonResult(kind_a,key,status,row_a,row_b,changed,tuple(row_warnings)))
    counts={status:sum(1 for result in results if result.status==status) for status in CompareStatus}
    return ComparisonSummary(kind_a,tuple(results),counts[CompareStatus.ADDED],counts[CompareStatus.REMOVED],counts[CompareStatus.MODIFIED],counts[CompareStatus.UNCHANGED],ambiguous,tuple(warnings))
