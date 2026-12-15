# v0.5 Manual User Acceptance Plan

Run on Windows with a copy of the synthetic examples. Do not use customer documents. Record the date, build hash, actual result and PASS/FAIL/NOT TESTED for each case.

| ID | Module/action | Expected result | Status |
|---|---|---|---|
| UAT-01 | PDF–DOCX normal comparison | findings, reports and separate output; originals unchanged | NOT TESTED |
| UAT-02 | Long 500-page comparison | staged progress; 100% only after completion | NOT TESTED |
| UAT-03 | Cancel during analysis | “Annullerer” then cancelled; restart works; no partial valid result | NOT TESTED |
| UAT-04 | Close with X during analysis | controlled shutdown; no Qt-thread error or orphan process | NOT TESTED |
| UAT-05 | PDF text diagnosis | raw/normalized details, filters and CSV/HTML export work | NOT TESTED |
| UAT-06 | Corrupt/encrypted PDFs | controlled diagnostic result; original unchanged | NOT TESTED |
| UAT-07 | Word markers/comments | highlights/comments open in Word without repair prompt | NOT TESTED |
| UAT-08 | Sensitive words | Danish single/multi-word terms highlighted yellow; count shown; separate DOCX; original unchanged | NOT TESTED |
| UAT-09 | Ordlister and regler | list opens, validates and remains local | NOT TESTED |
| UAT-10 | Terminology/project workflow | import, filters, navigation and save work | NOT TESTED |
| UAT-11 | Languages | Danish, English, French, Swedish, Norwegian Bokmål and German labels/help are usable and not clipped | NOT TESTED |

These are acceptance tests, not evidence that the underlying automated tests are absent. Word/OnlyOffice, visual layout and a real manual close/cancel interaction remain open gates.
