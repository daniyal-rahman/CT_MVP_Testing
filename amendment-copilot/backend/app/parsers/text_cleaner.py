# Purpose: Clean and normalize extracted text
# CRITICAL: Remove artifacts, normalize whitespace, preserve structure

import re

class TextCleaner:
    """Clean and normalize extracted text"""
    
    @staticmethod
    def clean(text: str) -> str:
        """Apply all cleaning steps"""
        text = TextCleaner.remove_extra_whitespace(text)
        text = TextCleaner.normalize_line_breaks(text)
        text = TextCleaner.remove_page_numbers(text)
        text = TextCleaner.remove_headers_footers(text)
        return text
    
    @staticmethod
    def remove_extra_whitespace(text: str) -> str:
        """Remove excessive spaces"""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        # Remove spaces at line start/end
        text = '\n'.join(line.strip() for line in text.split('\n'))
        return text
    
    @staticmethod
    def normalize_line_breaks(text: str) -> str:
        """Normalize line breaks"""
        # Replace multiple newlines with max 2
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text
    
    @staticmethod
    def remove_page_numbers(text: str) -> str:
        """Remove common page number patterns"""
        # Pattern: "Page X of Y" or just "X" at line start
        text = re.sub(r'^\s*Page\s+\d+\s+of\s+\d+\s*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        return text
    
    @staticmethod
    def remove_headers_footers(text: str) -> str:
        """Remove common header/footer patterns"""
        # Pattern: "CONFIDENTIAL" or "Protocol XYZ-123" repeated
        lines = text.split('\n')
        
        # Remove lines that appear too frequently (likely headers/footers)
        line_counts = {}
        for line in lines:
            if line.strip():
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # If line appears more than 5 times, likely header/footer
        cleaned_lines = []
        for line in lines:
            if line_counts.get(line, 0) <= 5:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)

