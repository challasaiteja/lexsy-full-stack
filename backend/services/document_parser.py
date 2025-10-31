"""
Document parsing service for extracting text from .docx files
"""
from docx import Document
from pathlib import Path


class DocumentParser:
    """Parse .docx documents and extract text content"""
    
    def extract_text(self, file_path: str | Path) -> str:
        """
        Extract all text from a .docx file including paragraphs and tables
        
        Args:
            file_path: Path to the .docx file
            
        Returns:
            Extracted text content
        """
        doc = Document(file_path)
        text_parts = []
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)
        
        return "\n".join(text_parts)
