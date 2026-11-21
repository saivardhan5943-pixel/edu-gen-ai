"""
EduGenius AI - PowerPoint Presentation Reader
Extracts structured slides, text frames, and notes from PPTX files.
"""

from pathlib import Path
from pptx import Presentation


class PPTReader:
    """Extracts slide content and speaker notes from PPTX files."""

    @staticmethod
    def extract_text(file_path: str | Path) -> dict:
        """
        Extract presentation text slide-by-slide.
        Returns:
            {
                "total_slides": int,
                "slides": [{"slide_num": int, "title": str, "content": str, "notes": str}],
                "full_text": str
            }
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Presentation not found at: {file_path}")

        prs = Presentation(str(path))
        slides_data = []
        full_text_parts = []

        for idx, slide in enumerate(prs.slides, start=1):
            slide_title = ""
            slide_texts = []

            for shape in slide.shapes:
                if shape.has_text_frame:
                    text = shape.text_frame.text.strip()
                    if shape == slide.shapes.title:
                        slide_title = text
                    elif text:
                        slide_texts.append(text)

            notes_text = ""
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                notes_text = slide.notes_slide.notes_text_frame.text.strip()

            content_str = "\n".join(slide_texts)
            slides_data.append({
                "slide_num": idx,
                "title": slide_title or f"Slide {idx}",
                "content": content_str,
                "notes": notes_text
            })

            combined = f"--- [Slide {idx}: {slide_title or 'Slide'}] ---\n{content_str}"
            if notes_text:
                combined += f"\nSpeaker Notes: {notes_text}"
            full_text_parts.append(combined)

        return {
            "total_slides": len(prs.slides),
            "slides": slides_data,
            "full_text": "\n\n".join(full_text_parts)
        }
