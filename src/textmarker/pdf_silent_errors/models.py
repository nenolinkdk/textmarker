from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional

class FindingCategory(str, Enum):
    PARSER_DISAGREEMENT="PARSER_DISAGREEMENT"; PAGE_COUNT_MISMATCH="PAGE_COUNT_MISMATCH"
    EMPTY_TEXT_LAYER="EMPTY_TEXT_LAYER"; LOW_TEXT_DENSITY="LOW_TEXT_DENSITY"
    POSSIBLE_MISSING_TEXT="POSSIBLE_MISSING_TEXT"; POSSIBLE_DUPLICATE_TEXT="POSSIBLE_DUPLICATE_TEXT"
    READING_ORDER_RISK="READING_ORDER_RISK"; UNICODE_ANOMALY="UNICODE_ANOMALY"
    LIGATURE_ANOMALY="LIGATURE_ANOMALY"; HYPHENATION_RISK="HYPHENATION_RISK"
    REPEATED_HEADER_FOOTER="REPEATED_HEADER_FOOTER"; POSSIBLE_OCR_REQUIRED="POSSIBLE_OCR_REQUIRED"
    PARSER_ERROR="PARSER_ERROR"

class Severity(str, Enum):
    INFO="info"; WARNING="warning"; ERROR="error"

@dataclass(frozen=True)
class PageText:
    page_number: int
    raw_text: str
    normalized_text: str
    word_count: int
    char_count: int
    has_images: bool = False

@dataclass(frozen=True)
class Finding:
    finding_id: str
    page_number: Optional[int]
    category: FindingCategory
    severity: Severity
    evidence: str
    rationale: str
    primary_excerpt: str = ""
    secondary_excerpt: str = ""
    manual_check: str = "Kontrollér siden manuelt."

@dataclass
class DiagnosisResult:
    file_reference: str
    parser_names: dict[str, str]
    page_count: int = 0
    analyzed_pages: int = 0
    parser_disagreement_pages: int = 0
    text_layer_problem_pages: int = 0
    findings: list[Finding] = field(default_factory=list)
    status: str = "not_started"
    duration_ms: float = 0.0
    errors: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    state_history: list[str] = field(default_factory=list)

    @property
    def counts_by_category(self):
        return {c.value: sum(f.category == c for f in self.findings) for c in FindingCategory
                if any(f.category == c for f in self.findings)}
