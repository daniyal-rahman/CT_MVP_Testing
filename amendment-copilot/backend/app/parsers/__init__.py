# Purpose: Factory pattern for parser selection

from .base_parser import BaseParser
from .pdf_parser import PDFParser
from .docx_parser import DOCXParser
from .text_cleaner import TextCleaner

def get_parser(file_type: str) -> BaseParser:
    """Factory function to get appropriate parser"""
    if file_type == "pdf":
        return PDFParser()
    elif file_type in ["docx", "doc"]:
        return DOCXParser()
    else:
        raise ValueError(f"Unsupported file type: {file_type}")

__all__ = ["get_parser", "TextCleaner", "BaseParser"]

