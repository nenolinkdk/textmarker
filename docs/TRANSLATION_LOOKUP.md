# Translation lookup

## Use

Open **Oversættelsesordliste** in the application header. Load an `.xlsx` file with `Source` in column A and `Translation` in column B, then load a `.docx`, text-based `.pdf` or UTF-8 `.txt` document. Matching words and expressions are shown as links in the read-only viewer. Click a link to display the translation.

The implementation is local and does not send the dictionary or document to a service. It supports Unicode whole-word matching, case-insensitive comparison, longest-expression priority and multiple distinct translations for duplicate source entries. Scanned/image-only PDFs require OCR and therefore do not produce matches.

For DOCX files, **Opret Word-kopi med oversættelseskommentarer** creates a separate OOXML copy with native Word comments containing the source expression and all translations. Existing package content is copied and the original file is not modified. Word controls whether comments appear as balloons, cards or in the comments pane, so exact mouseover/expand behavior depends on the Word version and user settings.

## Word and Acrobat boundary

The public Word JavaScript API exposes selection-related events, not a general mouse-hover event for ordinary document text. Acrobat direct integration would require a separate Acrobat SDK plug-in. The current module therefore provides the safe internal fallback. A future Word Office add-in could use selection rather than hover and keep the dictionary in a task pane.
