"""Extração de texto de PDF."""
import io

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None


def extract_text_from_pdf(raw: bytes) -> str:
    if PdfReader is None:
        raise RuntimeError("pypdf não instalado. Rode: pip install -r requirements.txt")
    reader = PdfReader(io.BytesIO(raw))
    parts = []
    for page in reader.pages:
        try:
            parts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(parts)
