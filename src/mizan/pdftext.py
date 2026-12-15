"""Lecture du texte des rapports PDF.

Deux méthodes, de la plus rapide à la plus fidèle à la mise en page :
  1. pypdfium2 : très rapide (moins d'une seconde pour 100 pages), utilisée
     pour lire tout le document ;
  2. pdfplumber en mode « layout » : plus lente, mais respecte mieux les
     colonnes ; utile comme deuxième tentative sur une page difficile.
Une troisième méthode, la lecture de l'image de la page par un modèle de
vision, viendra plus tard pour les pages dont le texte est abîmé.
"""

from __future__ import annotations

from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium


def read_pages(pdf_path: str | Path) -> list[str]:
    """Texte de chaque page (index 0 = page 1), lu avec pypdfium2."""
    document = pdfium.PdfDocument(str(pdf_path))
    try:
        pages = []
        for page in document:
            textpage = page.get_textpage()
            text = textpage.get_text_range()
            pages.append(text.replace("\r\n", "\n").replace("\r", "\n"))
            textpage.close()
            page.close()
        return pages
    finally:
        document.close()


def read_page_layout(pdf_path: str | Path, page_number: int) -> str:
    """Texte d'une seule page (numérotée à partir de 1), en respectant la mise en page."""
    with pdfplumber.open(str(pdf_path)) as pdf:
        return pdf.pages[page_number - 1].extract_text(layout=True) or ""
