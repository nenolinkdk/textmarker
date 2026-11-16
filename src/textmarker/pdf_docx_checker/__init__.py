"""PDF/DOCX quality analysis primitives."""

from .models import Finding, DocumentSnapshot
from .analyzer import analyze_documents

__all__ = ["Finding", "DocumentSnapshot", "analyze_documents"]
