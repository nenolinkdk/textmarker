"""Temporary, read-only terminology-set comparisons."""
from __future__ import annotations
import csv
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from .csv_io import CANONICAL_FIELDS, preview_csv
from .repository import normalize_language_tag

@dataclass(frozen=True)
class SetRow:
    source: str
    concept_id: str
    term_id: str
    language: str
    term: str
    definition: str
    status: str
    source_reference: str

@dataclass(frozen=True)
class SetResult:
    rows: tuple[SetRow, ...]
    conflicts: tuple[dict, ...]
    source_counts: dict[str, int]
    operation: str
    source_map: dict[tuple[str,str], tuple[str,...]]

def _key(language: str, term: str) -> tuple[str, str]:
    return normalize_language_tag(language), unicodedata.normalize('NFC', term.strip()).casefold()

def load_set_file(path: str | Path) -> tuple[SetRow, ...]:
    path = Path(path); preview = preview_csv(path)
    missing = [field for field in CANONICAL_FIELDS if field not in preview.headers]
    if missing: raise ValueError(f'CSV mangler canonical kolonner: {", ".join(missing)}')
    rows=[]
    for index, row in enumerate(preview.rows, 2):
        if not row.get('term','').strip() or not row.get('language','').strip():
            raise ValueError(f'Række {index}: term og language er obligatoriske')
        try: language=normalize_language_tag(row['language'])
        except ValueError as exc: raise ValueError(f'Række {index}: ugyldig language') from exc
        rows.append(SetRow(path.name,row.get('concept_id',''),row.get('term_id',''),language,row['term'],row.get('definition',''),row.get('approval_status',''),row.get('source_reference','')))
    return tuple(rows)

def compare_sets(files: list[str | Path], operation: str = 'union') -> SetResult:
    if not 1 <= len(files) <= 5: raise ValueError('Vælg mellem én og fem terminologifiler')
    loaded=[load_set_file(path) for path in files]
    by_source={str(Path(path).name): rows for path,rows in zip(files,loaded)}
    keyed={name: {_key(row.language,row.term): row for row in rows} for name,rows in by_source.items()}
    keys=set().union(*(set(items) for items in keyed.values())) if operation == 'union' else set.intersection(*(set(items) for items in keyed.values()))
    result=[]; conflicts=[]; source_map={}
    for key in sorted(keys):
        values=[items[key] for items in keyed.values() if key in items]
        source_map[key]=tuple(v.source for v in values)
        result.extend(values[:1])
        definitions={v.definition for v in values if v.definition}; statuses={v.status for v in values if v.status}
        if len(definitions)>1: conflicts.append({'term':values[0].term,'language':values[0].language,'sources':[v.source for v in values],'values':[v.definition for v in values],'type':'definition'})
        if len(statuses)>1: conflicts.append({'term':values[0].term,'language':values[0].language,'sources':[v.source for v in values],'values':[v.status for v in values],'type':'status'})
    return SetResult(tuple(result),tuple(conflicts),{name:len(rows) for name,rows in by_source.items()},operation,source_map)

def export_set_result(result: SetResult, destination: str | Path) -> Path:
    destination=Path(destination)
    if destination.exists(): raise FileExistsError(destination)
    with destination.open('w',encoding='utf-8-sig',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=('term','language','sources','source_count','definition','status','conflicts'))
        writer.writeheader(); conflict_keys={(c['language'],_key(c['language'],c['term'])[1]) for c in result.conflicts}
        for row in result.rows:
            sources=result.source_map.get(_key(row.language,row.term),(row.source,))
            writer.writerow({'term':row.term,'language':row.language,'sources':';'.join(sorted(set(sources))),'source_count':len(set(sources)),'definition':row.definition,'status':row.status,'conflicts':'yes' if (row.language,_key(row.language,row.term)[1]) in conflict_keys else ''})
    return destination
