"""
EduGenius AI - Unified Document Processing & Chunking Service
Integrates PDF, PPTX, DOCX, TXT, and Image ingestion with smart chunking.
"""

from pathlib import Path
from docx import Document as DocxDocument
from document_engine.pdf_reader import PDFReader
from document_engine.ppt_reader import PPTReader
from document_engine.ocr_engine import OCREngine


class DocumentProcessor:
    """Unified ingest for academic documents into chunked vector records."""

    @classmethod
    def process_file(cls, file_path: str | Path) -> dict:
        """
        Process any supported document type.
        Returns:
            {
                "file_type": str,
                "full_text": str,
                "page_count": int,
                "chunks": list[dict] # {"chunk_id": int, "text": str, "source_page": int}
            }
        """
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext == ".pdf":
            data = PDFReader.extract_text(path)
            full_text = data["full_text"]
            page_count = data["total_pages"]
            chunks = cls._chunk_pages(data["pages"])
            file_type = "pdf"

        elif ext in [".ppt", ".pptx"]:
            data = PPTReader.extract_text(path)
            full_text = data["full_text"]
            page_count = data["total_slides"]
            chunks = cls._chunk_slides(data["slides"])
            file_type = "pptx"

        elif ext in [".doc", ".docx"]:
            doc = DocxDocument(str(path))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            full_text = "\n\n".join(paragraphs)
            page_count = max(1, len(paragraphs) // 10)
            chunks = cls._chunk_plain_text(full_text)
            file_type = "docx"

        elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".webp"]:
            data = OCREngine.extract_text_from_image(path)
            full_text = data["text"]
            page_count = 1
            chunks = [{"chunk_id": 1, "text": full_text, "source_page": 1}]
            file_type = "image"

        else: # Default text / markdown / code file
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                full_text = f.read()
            page_count = max(1, len(full_text.splitlines()) // 40)
            chunks = cls._chunk_plain_text(full_text)
            file_type = "txt"

        return {
            "file_type": file_type,
            "full_text": full_text,
            "page_count": page_count,
            "chunks": chunks
        }

    @staticmethod
    def _chunk_pages(pages: list[dict], chunk_size: int = 400) -> list[dict]:
        """Split page texts into overlapping chunks with page provenance."""
        chunks = []
        chunk_id = 1
        for page in pages:
            text = page["text"]
            words = text.split()
            if not words:
                continue

            # If page is short, keep as single chunk
            if len(words) <= chunk_size:
                chunks.append({
                    "chunk_id": chunk_id,
                    "text": text,
                    "source_page": page["page_num"]
                })
                chunk_id += 1
            else:
                # Sliding window chunking
                step = chunk_size - 80
                for i in range(0, len(words), step):
                    chunk_words = words[i:i + chunk_size]
                    chunks.append({
                        "chunk_id": chunk_id,
                        "text": " ".join(chunk_words),
                        "source_page": page["page_num"]
                    })
                    chunk_id += 1
        return chunks

    @staticmethod
    def _chunk_slides(slides: list[dict]) -> list[dict]:
        """Create chunks from presentation slides."""
        chunks = []
        for slide in slides:
            content = f"Title: {slide['title']}\n{slide['content']}"
            if slide["notes"]:
                content += f"\nNotes: {slide['notes']}"
            chunks.append({
                "chunk_id": slide["slide_num"],
                "text": content,
                "source_page": slide["slide_num"]
            })
        return chunks

    @staticmethod
    def _chunk_plain_text(text: str, chunk_words: int = 300) -> list[dict]:
        """Split plain text into segments."""
        words = text.split()
        chunks = []
        chunk_id = 1
        step = chunk_words - 50
        for i in range(0, len(words), step):
            segment = words[i:i + chunk_words]
            approx_page = (i // 350) + 1
            chunks.append({
                "chunk_id": chunk_id,
                "text": " ".join(segment),
                "source_page": approx_page
            })
            chunk_id += 1
        return chunks
