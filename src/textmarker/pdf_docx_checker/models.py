from dataclasses import dataclass, asdict
from typing import Optional

REPORT_FIELDS = ("finding_id", "severity", "category", "pdf_page", "pdf_excerpt", "docx_paragraph", "docx_excerpt", "confidence", "suggested_action", "review_status", "comment_id")

@dataclass(frozen=True)
class Segment:
    index: int
    text: str
    location: int
    kind: str = "paragraph"

@dataclass(frozen=True)
class DocumentSnapshot:
    name: str
    segments: tuple[Segment, ...]
    page_count: int = 0
    paragraph_count: int = 0

@dataclass(frozen=True)
class Finding:
    finding_id: str
    severity: str
    category: str
    pdf_page: Optional[int]
    pdf_excerpt: str
    docx_paragraph: Optional[int]
    docx_excerpt: str
    confidence: str
    suggested_action: str
    review_status: str = "Ny"
    comment_id: str = ""

    def as_dict(self):
        return asdict(self)
