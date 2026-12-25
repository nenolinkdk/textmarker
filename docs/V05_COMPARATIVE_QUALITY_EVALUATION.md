# E.6 Comparative Quality Evaluation

Actual synthetic PDF and DOCX files are generated and parsed through the E.1 extractors. Tests cover identical text with different PDF line layout and a concrete missing word. Identical text produces zero text findings; the missing-word fixture produces `MISSING_TEXT` only on the corresponding strong alignment.

The customer reference chapter is not available locally, so the 12 historical false positives and the `The quiet war had begun.` case cannot be independently scored. Production precision/recall claims are therefore not made.
