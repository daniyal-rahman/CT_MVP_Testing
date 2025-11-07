# Purpose: Extract text from PDF files
# CRITICAL: Handle multi-column layouts, tables, headers/footers

from pypdf import PdfReader
from typing import Dict, Any
from .base_parser import BaseParser

class PDFParser(BaseParser):
    """Extract text from PDF files"""
    
    def extract_text(self, file_path: str) -> str:
        """Extract all text from PDF"""
        try:
            reader = PdfReader(file_path)
            
            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            # Join with double newline between pages
            full_text = "\n\n".join(text_parts)
            
            return full_text
            
        except Exception as e:
            raise RuntimeError(f"Failed to extract text from PDF: {e}")
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract PDF metadata"""
        try:
            reader = PdfReader(file_path)
            
            metadata = {
                "page_count": len(reader.pages),
            }
            
            # Try to extract document info
            if reader.metadata:
                metadata.update({
                    "title": str(reader.metadata.get("/Title", "")),
                    "author": str(reader.metadata.get("/Author", "")),
                    "subject": str(reader.metadata.get("/Subject", "")),
                    "creator": str(reader.metadata.get("/Creator", "")),
                })
            
            return metadata
            
        except Exception as e:
            return {"error": str(e)}

