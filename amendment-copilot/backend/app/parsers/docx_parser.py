# Purpose: Extract text from Word documents
# CRITICAL: Preserve section structure, handle tables

from docx import Document
from typing import Dict, Any
from .base_parser import BaseParser

class DOCXParser(BaseParser):
    """Extract text from DOCX files"""
    
    def extract_text(self, file_path: str) -> str:
        """Extract all text from DOCX"""
        try:
            doc = Document(file_path)
            
            text_parts = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                table_text = self._extract_table_text(table)
                if table_text:
                    text_parts.append(table_text)
            
            return "\n\n".join(text_parts)
            
        except Exception as e:
            raise RuntimeError(f"Failed to extract text from DOCX: {e}")
    
    def _extract_table_text(self, table) -> str:
        """Extract text from a Word table"""
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            rows.append(" | ".join(cells))
        return "\n".join(rows)
    
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract DOCX metadata"""
        try:
            doc = Document(file_path)
            core_props = doc.core_properties
            
            return {
                "paragraph_count": len(doc.paragraphs),
                "table_count": len(doc.tables),
                "title": core_props.title or "",
                "author": core_props.author or "",
                "subject": core_props.subject or "",
                "created": core_props.created.isoformat() if core_props.created else None,
                "modified": core_props.modified.isoformat() if core_props.modified else None,
            }
            
        except Exception as e:
            return {"error": str(e)}

