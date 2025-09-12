from __future__ import annotations
import io
from typing import Tuple

SUPPORTED_EXTS = {"pdf", "docx", "txt"}

def detect_ext(filename: str) -> str:
    name = filename.lower()
    return name.split(".")[-1] if "." in name else ""


def extract_text_from_pdf(file_bytes: bytes) -> str:
    import fitz  # PyMuPDF
    text_parts = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts).strip()

def extract_text_from_docx(file_bytes: bytes) -> str:
    import mammoth
    result = mammoth.extract_raw_text(io.BytesIO(file_bytes))
    return (result.value or "").strip()

def extract_text_from_txt(file_bytes: bytes) -> str:
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="ignore")

def extract_any(filename: str, file_bytes: bytes) -> Tuple[str, str]:
    """Return (ext, text). Raises ValueError on unsupported ext."""
    ext = detect_ext(filename)
    if ext not in SUPPORTED_EXTS:
        raise ValueError("Unsupported file type. Use .pdf, .docx, or .txt")

    if ext == "pdf":
        text = extract_text_from_pdf(file_bytes)
    elif ext == "docx":
        text = extract_text_from_docx(file_bytes)
    else:  # txt
        text = extract_text_from_txt(file_bytes)

    return ext, text


def split_into_paragraphs(src: str) -> list[str]:
    norm = src.replace("\r\n", "\n").strip()
    if not norm:
        return []
    parts = [p.strip() for p in norm.split("\n\n") if p.strip()]
    return parts or [norm]
