import re, unicodedata
from pathlib import Path
from .models import PageText

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    return re.sub(r"\s+", " ", text).strip()

def _page(number, raw, images=False):
    normalized = normalize(raw)
    return PageText(number, raw, normalized, len(normalized.split()), len(normalized), images)

def extract_primary(path: Path):
    try:
        import fitz
        doc = fitz.open(str(path))
        pages = [_page(i + 1, p.get_text("text") or "", bool(p.get_images(full=True))) for i, p in enumerate(doc)]
        return pages, f"PyMuPDF {getattr(fitz, '__doc__', '').split()[1] if getattr(fitz, '__doc__', '') else 'unknown'}"
    except Exception as exc:
        raise RuntimeError(f"Primær parser fejlede: {exc}") from exc

def extract_secondary(path: Path):
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("Sekundær parser pypdf er ikke installeret") from exc
    try:
        reader = PdfReader(str(path), strict=False)
        pages = [_page(i + 1, p.extract_text() or "") for i, p in enumerate(reader.pages)]
        import pypdf
        return pages, f"pypdf {getattr(pypdf, '__version__', 'unknown')}"
    except Exception as exc:
        raise RuntimeError(f"Sekundær parser fejlede: {exc}") from exc
