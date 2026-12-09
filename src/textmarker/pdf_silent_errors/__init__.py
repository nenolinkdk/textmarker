"""GUI-independent diagnosis of silent PDF text extraction errors."""

from .engine import diagnose_pdf
from .models import DiagnosisResult, Finding, FindingCategory, Severity

__all__ = ["diagnose_pdf", "DiagnosisResult", "Finding", "FindingCategory", "Severity"]
