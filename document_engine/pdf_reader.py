"""
EduGenius AI - PDF Extraction Engine
Extracts page-indexed structured text from PDF documents using pypdf.
"""

from pathlib import Path
from pypdf import PdfReader


class PDFReader:
    """Extracts text and page structure from PDF documents."""

    @staticmethod
    def extract_text(file_path: str | Path) -> dict:
        """
        Extract text page-by-page.
        Returns:
            {
                "total_pages": int,
                "pages": [{"page_num": int, "text": str}],
                "full_text": str
            }
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found at: {file_path}")

        reader = PdfReader(str(path))
        pages_data = []
        full_text_parts = []

        for idx, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()
            pages_data.append({
                "page_num": idx,
                "text": text
            })
            if text:
                full_text_parts.append(f"--- [Page {idx}] ---\n{text}")

        return {
            "total_pages": len(reader.pages),
            "pages": pages_data,
            "full_text": "\n\n".join(full_text_parts)
        }
