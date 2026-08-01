from pathlib import Path


def extract_text(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return _extract_pdf(file_path)
    elif ext == ".docx":
        return _extract_docx(file_path)
    elif ext == ".txt":
        return Path(file_path).read_text(encoding="utf-8")
    else:
        raise ValueError(f"Format non supporté : {ext} (attendu: .pdf, .docx, .txt)")


def _extract_pdf(file_path: str) -> str:
    import pdfplumber

    pages_text = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            pages_text.append(page.extract_text() or "")
    full_text = "\n\n".join(pages_text).strip()
    if len(full_text) < 200:
        return _extract_pdf_fallback_pypdf(file_path)
    return full_text


def _extract_pdf_fallback_pypdf(file_path: str) -> str:
    from pypdf import PdfReader

    reader = PdfReader(file_path)
    return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()


def _extract_docx(file_path: str) -> str:
    import docx

    doc = docx.Document(file_path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
