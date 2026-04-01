"""Font management module for KDP Puzzle Generator.

This module handles registration of TrueType fonts with ReportLab for use in PDF generation.
"""

import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class FontManager:
    """Manages font registration and availability for PDF generation."""
    
    @staticmethod
    def register_fonts(fonts_dir: str) -> None:
        """
        Register TrueType fonts with ReportLab.
        
        Args:
            fonts_dir: Directory containing font files
            
        Registers:
            - "Avenir" from AvenirNext-Regular.ttf
            - "AvenirBold" from AvenirNext-Bold.ttf
        
        Raises:
            FileNotFoundError: If font files are missing
        """
        # Define font files
        regular_font = "AvenirNext-Regular.ttf"
        bold_font = "AvenirNext-Bold.ttf"
        
        # Construct full paths
        regular_path = os.path.join(fonts_dir, regular_font)
        bold_path = os.path.join(fonts_dir, bold_font)
        
        # Check if font files exist
        if not os.path.exists(regular_path):
            raise FileNotFoundError(
                f"Error: Font Manager: Font file '{regular_font}' not found in '{fonts_dir}'"
            )
        
        if not os.path.exists(bold_path):
            raise FileNotFoundError(
                f"Error: Font Manager: Font file '{bold_font}' not found in '{fonts_dir}'"
            )
        
        # Register fonts with ReportLab
        try:
            pdfmetrics.registerFont(TTFont("Avenir", regular_path))
            pdfmetrics.registerFont(TTFont("AvenirBold", bold_path))
        except Exception as e:
            raise RuntimeError(
                f"Error: Font Manager: Unable to register fonts: {str(e)}"
            )
