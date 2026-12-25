from dataclasses import dataclass

from .sequential_alignment import AlignmentResult


@dataclass(frozen=True)
class AlignmentQuality:
    true_positives: int
    false_positives: int
    false_negatives: int
    unmatched: int
    ambiguous: int
    position_correct: int
    precision: float
    recall: float
    f1: float
    position_accuracy: float


def _key(result: AlignmentResult):
    return (result.alignment_type, result.pdf.unit_ids if result.pdf else (), result.docx.unit_ids if result.docx else ())


def measure_alignment_quality(predicted: tuple[AlignmentResult, ...], reference: tuple[AlignmentResult, ...]) -> AlignmentQuality:
    expected = {_key(result) for result in reference}; actual = {_key(result) for result in predicted}
    tp = len(expected & actual); fp = len(actual - expected); fn = len(expected - actual)
    accepted = [result for result in predicted if result.alignment_type not in ('UNMATCHED_PDF', 'UNMATCHED_DOCX')]
    unmatched = sum(result.alignment_type in ('UNMATCHED_PDF', 'UNMATCHED_DOCX') for result in predicted)
    ambiguous = sum(result.confidence in ('weak', 'uncertain') for result in predicted)
    precision = tp / len(actual) if actual else 1.0
    recall = tp / len(expected) if expected else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    position_correct = sum(_key(result) in expected for result in accepted)
    return AlignmentQuality(tp, fp, fn, unmatched, ambiguous, position_correct, precision, recall, f1, position_correct / len(accepted) if accepted else 1.0)
