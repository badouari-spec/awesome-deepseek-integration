"""TYEBARA — Service de parsing documents (CV + Fiches de poste)"""
import io
import re
import unicodedata
from pathlib import Path


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_pdf(data: bytes) -> str:
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages]
        return clean_text("\n".join(pages))
    except ImportError:
        pass
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(data))
        return clean_text(" ".join(p.extract_text() or "" for p in reader.pages))
    except Exception:
        return "[Erreur lecture PDF]"


def parse_docx(data: bytes) -> str:
    try:
        import docx
        from docx import Document
        doc = Document(io.BytesIO(data))
        return clean_text("\n".join(p.text for p in doc.paragraphs))
    except Exception:
        return "[Erreur lecture DOCX]"


def parse_odt(data: bytes) -> str:
    try:
        from odf.opendocument import load as odf_load
        from odf.text import P
        doc = odf_load(io.BytesIO(data))
        paragraphs = doc.getElementsByType(P)
        return clean_text("\n".join(str(p) for p in paragraphs))
    except Exception:
        return "[Erreur lecture ODT]"


def parse_image_ocr(data: bytes) -> str:
    try:
        import pytesseract
        from PIL import Image
        img = Image.open(io.BytesIO(data))
        return clean_text(pytesseract.image_to_string(img, lang="fra+eng"))
    except Exception:
        return "[OCR non disponible — installez pytesseract]"


def parse_txt(data: bytes) -> str:
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return clean_text(data.decode(enc))
        except Exception:
            continue
    return "[Erreur décodage texte]"


def parse_html(data: bytes) -> str:
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(data, "html.parser")
        return clean_text(soup.get_text(separator=" "))
    except Exception:
        return clean_text(re.sub(r"<[^>]+>", " ", data.decode("utf-8", errors="ignore")))


def parse_xlsx(data: bytes) -> str:
    try:
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        lines = []
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                lines.append(" | ".join(str(c) for c in row if c is not None))
        return clean_text("\n".join(lines))
    except Exception:
        return "[Erreur lecture XLSX]"


def parse_rtf(data: bytes) -> str:
    try:
        from striprtf.striprtf import rtf_to_text
        return clean_text(rtf_to_text(data.decode("latin-1", errors="ignore")))
    except Exception:
        raw = data.decode("latin-1", errors="ignore")
        return clean_text(re.sub(r"\\[a-z]+\d*\s?|\{|\}", " ", raw))


def extract_text(filename: str, data: bytes) -> str:
    """Extrait le texte brut depuis n'importe quel format de document."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return parse_pdf(data)
    elif ext in (".docx", ".doc"):
        return parse_docx(data)
    elif ext == ".odt":
        return parse_odt(data)
    elif ext == ".rtf":
        return parse_rtf(data)
    elif ext in (".txt", ".text"):
        return parse_txt(data)
    elif ext in (".html", ".htm"):
        return parse_html(data)
    elif ext in (".xlsx", ".xls"):
        return parse_xlsx(data)
    elif ext in (".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"):
        return parse_image_ocr(data)
    else:
        # Essai générique texte brut
        return parse_txt(data)
