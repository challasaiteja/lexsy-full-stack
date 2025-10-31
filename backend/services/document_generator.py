"""
Document generation service for creating completed documents
"""
from docx import Document
from typing import Dict, List, Any
from pathlib import Path


class DocumentGenerator:
    """Generate completed documents by replacing placeholders with filled values"""
    
    def generate(
        self,
        original_path: str | Path,
        placeholders: List[Dict],
        filled_values: Dict[str, Any],
        output_path: str | Path
    ) -> None:
        """
        Generate a new document with placeholders replaced by filled values
        
        Args:
            original_path: Path to the original document
            placeholders: List of identified placeholders
            filled_values: Dictionary of filled values (any type)
            output_path: Path for the output document
        """
        doc = Document(original_path)
        
        # Create replacement map (convert all values to strings)
        replacement_map = self._create_replacement_map(placeholders, filled_values)
        
        # Replace in paragraphs
        for paragraph in doc.paragraphs:
            self._replace_in_paragraph(paragraph, replacement_map)
        
        # Replace in tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self._replace_in_paragraph(paragraph, replacement_map)
        
        # Save the modified document
        doc.save(output_path)
    
    def _create_replacement_map(
        self, 
        placeholders: List[Dict], 
        filled_values: Dict[str, Any]
    ) -> Dict[str, str]:
        """Create a mapping of original text to replacement values"""
        return {
            placeholder["original_text"]: str(filled_values[placeholder["name"]])
            for placeholder in placeholders
            if placeholder["name"] in filled_values
        }
    
    def _replace_in_paragraph(self, paragraph, replacement_map: Dict[str, str]) -> None:
        """
        Replace text in a paragraph while preserving formatting
        
        Args:
            paragraph: The paragraph object
            replacement_map: Dictionary mapping original text to replacement text
        """
        full_text = paragraph.text
        
        # Check if any replacements are needed
        if not any(original in full_text for original in replacement_map):
            return
        
        # Perform all replacements
        new_text = full_text
        for original, replacement in replacement_map.items():
            new_text = new_text.replace(original, replacement)
        
        # Update paragraph if text changed
        if new_text != full_text:
            # Clear existing runs and add new text
            for run in paragraph.runs:
                run.text = ""
            
            if paragraph.runs:
                paragraph.runs[0].text = new_text
            else:
                paragraph.add_run(new_text)
