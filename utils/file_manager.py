"""
EduGenius AI - File System & Upload Manager
Validates, persists, and organizes student study uploads and generated materials.
"""

from pathlib import Path
import shutil
import uuid
from config.settings import UPLOADS_DIR


class FileManager:
    """Manages file storage, validations, and cleanup."""

    ALLOWED_EXTENSIONS = {
        "document": [".pdf", ".ppt", ".pptx", ".doc", ".docx", ".txt", ".md"],
        "image": [".png", ".jpg", ".jpeg", ".bmp", ".webp"]
    }

    @classmethod
    def save_uploaded_file(cls, uploaded_file) -> tuple[bool, Path | str, str]:
        """
        Validate and save an uploaded Streamlit file object.
        Returns: (success: bool, path: Path, file_type: str)
        """
        if uploaded_file is None:
            return False, "No file uploaded.", ""

        ext = Path(uploaded_file.name).suffix.lower()
        all_allowed = cls.ALLOWED_EXTENSIONS["document"] + cls.ALLOWED_EXTENSIONS["image"]

        if ext not in all_allowed:
            return False, f"Unsupported file format '{ext}'. Supported: {', '.join(all_allowed)}", ""

        unique_prefix = uuid.uuid4().hex[:8]
        safe_name = f"{unique_prefix}_{uploaded_file.name.replace(' ', '_')}"
        dest_path = UPLOADS_DIR / safe_name

        try:
            with open(dest_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            file_type = "image" if ext in cls.ALLOWED_EXTENSIONS["image"] else ext.replace(".", "")
            return True, dest_path, file_type
        except Exception as e:
            return False, f"Failed to save file: {str(e)}", ""
