# V0.5 comparison engine

## Scope and architecture

`textmarker.comparison.engine` is a local, GUI-independent comparison layer. It reads two CSV files through the existing `preview_csv` parser, detects the existing terminology, rule-pack or word-list schema, normalizes only comparison keys, and returns a deterministic `ComparisonSummary`. The GUI in `ui/comparison_window.py` consumes that model; `comparison/reports.py` serializes it to CSV or escaped offline HTML. No comparison path writes to SQLite or to source files.

## Supported inputs and identity

- Terminology uses the ten canonical columns and compares normalized `language + term`; concept and term IDs are retained as values, not treated as global identity.
- Rule packs reuse the existing canonical/v0.3/v0.2 schemas and use a valid `rule_id` as identity. All other relevant attributes are compared.
- Word lists use the existing `expression` format and compare normalized language plus expression. Optional frequency changes are reported; no missing frequency or language is invented.

UTF-8 and UTF-8 BOM are accepted, as are the existing comma/semicolon delimiters. Unicode NFC, trimming and case-folding are applied to keys only. Original values remain in `values_a` and `values_b`.

## Result model

`ComparisonResult` contains `file_type`, a tuple key, `CompareStatus` (`ADDED`, `REMOVED`, `MODIFIED`, `UNCHANGED`), both source rows, changed fields and warnings. Direction is fixed: ADDED exists only in B; REMOVED only in A. `ComparisonSummary` provides counts and warnings.

Duplicate normalized keys are never silently overwritten. The first row is used only as a deterministic representative, while an ambiguity warning is retained and counted. Such rows require manual review and are not presented as certain modifications.

## GUI and reports

The comparison window invalidates old results when file A, file B or type changes. Filters affect display only; exports always use the complete summary. CSV reports use UTF-8 BOM. HTML reports escape every source-derived value and contain no external resources or executable content. Terminologisæt can pass two selected, already validated sources into the same window without changing its existing result.

## Fixtures and tests

Reusable fixtures are in `data/comparison_examples/`: terminology, rule and word-list A/B pairs. Engine tests cover all four statuses, ordering, definitions, rule attributes, frequency, languages, Unicode, case folding, duplicates, invalid CSV, mixed types, empty schemas, source preservation and deterministic output. Report and GUI tests cover escaping, filters, example-pair loading and export behavior.
