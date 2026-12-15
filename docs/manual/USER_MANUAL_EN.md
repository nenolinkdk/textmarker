# Nenolink Text Tools v0.4.1 — User Manual

## Start and privacy

Launch the Windows TEST executable or the Python entry point. Processing is local; documents and reports are not uploaded. Select a project folder that contains only the files you intend to use.

## Main workflow

Open **Project Workflow**, create a project, choose source and target languages, select a project directory, import compatible canonical rule-pack CSV files, select the packs and activate them, then choose a DOCX and start scanning. Outputs are written under the project `outputs` directory and registered in File Inventory.

The scanner refuses incompatible language pairs, missing packs, conflicting rule IDs and existing output files. Cancellation does not publish incomplete outputs.

## Modules

- Text Marker: highlights selected expressions in a separate DOCX and produces a report.
- Translation Risk Scanner: reports rule-based translation risks.
- Language Interference Scanner: marks configured DA/Norwegian interference categories.
- Word Index: counts words with optional Danish/Norwegian stopword filtering.
- File Inventory: stores local file references and supports reuse.
- Glossaries & Rules: imports and validates local rule packs.
- Prompt Library: stores local prompt templates; no AI service is contacted.

## Colors and reports

Red, orange and yellow categories describe review priority, not confirmed translation errors. Review occurrence CSV and summary CSV together with the marked DOCX.

## Troubleshooting

Use unique output names, confirm that rule packs match the project pair, and remove stale output files only through normal file management. Unsupported DOCX structures are reported as warnings and are not rewritten unsafely.

## Limitations

TBX, TMX and XLIFF are not supported. Rule coverage is pack-dependent. Microsoft Word repair-warning verification remains a manual acceptance step.
Text Marker colors: TXT may use `expression%color`, while CSV uses the `color` column. Without a color, `yellow` is used. Use `%%` for a literal percent sign.
## Terminology

Open Terminology, click **Load example terms**, verify five entries, select a concept, edit or add terms, optionally import your own CSV, and export. Load example terms uses the bundled CSV directly; Import CSV is for an external file with preview and mapping. The ten canonical columns are `concept_id`, `term_id`, `language`, `term`, `definition`, `subject_field`, `source_reference`, `approval_status`, `client_id`, and `project_id`.
## Glossaries & Rules

A rule is a checkable expression; a rule pack groups rules for a language pair or purpose. Click **Load example rules** for five demonstration rules without a file dialog, or use **Import CSV** for your own files. Select rules for details, enable/disable them, and assign selected packs to a project profile. Assignment does not start scanning. Translation Risk, Language Interference, canonical rule-pack and glossary formats are different.
A concept stores the shared meaning; a term is a concrete designation; a translation is the term in another language; a synonym is an alternative term in the same language. Example: the concept “greeting” has `Hello` in English and `Hej` in Danish.
## PDF–DOCX Check

Choose PDF–DOCX Check in the main navigation. Select the original PDF and converted DOCX, or click **Load example pair**. Review the findings and use **Create marked DOCX** to create a separate control copy. Markers are short and colored: magenta missing text, blue changed text, orange extra text and purple repeated text. Choose Word comments: **All findings**, **Important findings only** or **None**; comments are created only for secure anchors, while uncertain findings require manual review. Export CSV or HTML. Original files are never changed.
# PDF text diagnosis (I.8B24B)

Choose a PDF and start diagnosis. The program compares PyMuPDF and pypdf, shows page findings and exports CSV/HTML. Findings are warnings, not necessarily errors. Use manual review or OCR when needed. The function can also be run before PDF–DOCX comparison; serious parser errors should be reviewed first.

## Sensitive words and expressions

In Text Marker, click **Mark sensitive words and expressions**. The Danish list marks possible matches with yellow highlighting and saves a separate DOCX. Findings are language warnings and must be reviewed in context; text is never changed automatically.
# Translation lookup

Open the module between Terminology and Glossaries & Rules. Load a local Excel dictionary and a document. Direct matches appear first; related expressions can be disabled. Click or hover a match to see translations. A separate Word copy can receive comments while the original is preserved.
