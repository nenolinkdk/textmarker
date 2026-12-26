# I.8B24E.7.1 DOCX Position Resolver

## Architecture

The resolver consumes the E.1 `StructuredDocument` and the actual DOCX file. It maps paragraph ID, run ID, raw character interval, context and boundary positions to concrete run spans and stable XML paths. It does not parse a second document representation and does not write the document.

## Fail-closed validation

`resolve_text_span()` verifies source path identity, document SHA-256, paragraph identity, raw range, exact raw text and optional context before returning `RESOLVED`. It returns `REJECTED` for mismatches and `FAILED` for unexpected resolver errors. No nearest-run or first-run fallback exists.

The result includes run IDs, character offsets within each run, XML paths, context and the exact resolved text. Spans may cross multiple runs and can be resolved repeatedly in one paragraph without shifting later positions.

## FSM

`UNRESOLVED → RESOLVING → VALIDATING → RESOLVED`; invalid identity/text/context enters `REJECTED`; unexpected resolver errors enter `FAILED`. Only `RESOLVED` is eligible for a later export adapter.

## Scope and limitations

This phase does not physically edit DOCX, add markers/comments or activate the new engine in the GUI. Boundary resolution for a future `MOVE_BOUNDARY` operation is represented but remains non-mutating. Full runtime integration requires a resolver-backed export adapter and packaged functional acceptance.
