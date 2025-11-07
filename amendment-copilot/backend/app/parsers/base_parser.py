# Purpose: Abstract base class for document parsers
# Pattern: Strategy pattern for different file types

from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseParser(ABC):
    """Abstract base class for document parsers"""
    
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """Extract raw text from document"""
        pass
    
    @abstractmethod
    def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract document metadata"""
        pass

