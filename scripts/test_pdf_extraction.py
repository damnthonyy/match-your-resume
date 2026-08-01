"""Vérifie que pdfplumber extrait proprement le texte du CV avant de coder le pipeline."""

import sys
from pathlib import Path

import pdfplumber

PDF_PATH = Path(__file__).parent.parent / "Curriculum-Antoine__En.pdf"


def main() -> None:
    with pdfplumber.open(PDF_PATH) as pdf:
        print(f"Pages: {len(pdf.pages)}\n")
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            preview = text[:200].replace("\n", " \\n ")
            print(f"--- page {i + 1}: {len(text)} chars ---")
            print(preview)
            print()


if __name__ == "__main__":
    main()
