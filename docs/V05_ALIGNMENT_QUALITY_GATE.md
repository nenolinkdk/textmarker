# I.8B24E.2.1 – Alignment Quality Gate

## Measurement units

The reference unit is one complete `AlignmentResult` relation: alignment type plus ordered PDF unit IDs plus ordered DOCX unit IDs. A relation is correct only when all three match the synthetic reference. Internal confidence never counts as correctness.

Metrics are calculated as:

- precision = true positive relations / predicted relations;
- recall = true positive relations / reference relations;
- F1 = harmonic mean of precision and recall;
- position accuracy = correctly matched accepted relations / accepted predicted relations.

Unmatched and weak/uncertain relations are reported separately. Synthetic reference documents cover exact alignment, line/paragraph regrouping, repeated text, missing/extra passages, Unicode and ligatures. Customer reference files were not present locally, so the 175-page chapter cannot be scored here.

## Gate result

The deterministic reference fixture passes with TP=2, FP=0, FN=0, precision=1.0, recall=1.0, F1=1.0 and position accuracy=1.0. This is a fixture result, not a production-quality claim. Large-document timing and RSS must be treated as diagnostic until broader fixtures are added.

## Isolated synthetic scale run

Warm-up was excluded. The run used one synthetic page/unit per page, identical ordered content and the current Python process RSS. Values are milliseconds and RSS bytes: 10 pages 2.20/0.59/3.62/23,588,864; 100 pages 5.80/2.55/2.00/23,969,792; 175 pages 9.34/5.17/4.05/24,424,448; 300 pages 16.78/7.78/7.01/25,001,984; 500 pages 28.15/15.15/11.28/26,017,792 (extraction-model construction / normalization-model construction / alignment / RSS). This is not a full PDF parser benchmark or a production SLA.
