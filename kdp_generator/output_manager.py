"""Output manager module for KDP Puzzle Generator.

This module handles output directory structure and file naming for generated PDFs.
"""

import os
from pathlib import Path


class OutputManager:
    """Manages output directory structure and file naming for KDP PDFs."""
    
    @staticmethod
    def create_output_path(topic: str, title: str) -> str:
        """
        Generate output path for KDP PDF.
        
        Args:
            topic: Word source topic (from filename)
            title: Book title
            
        Returns:
            Path in format: "output/{topic}/{title}_kdp.pdf"
            
        Creates directories if they don't exist.
        """
        # Create the output directory structure
        output_dir = os.path.join("output", topic)
        OutputManager.ensure_directory(output_dir)
        
        # Generate the filename
        filename = f"{title}_kdp.pdf"
        
        # Return the complete path
        return os.path.join(output_dir, filename)
    
    @staticmethod
    def ensure_directory(path: str) -> None:
        """
        Create directory if it doesn't exist.
        
        Args:
            path: Directory path to create
        """
        os.makedirs(path, exist_ok=True)
