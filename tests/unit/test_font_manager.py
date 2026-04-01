"""Unit tests for FontManager module.

Tests specific examples and edge cases for font registration functionality.
"""

import os
import tempfile
import shutil
import pytest
from reportlab.pdfbase import pdfmetrics
from kdp_generator.font_manager import FontManager


class TestFontManager:
    """Unit tests for FontManager class."""
    
    def test_successful_font_registration(self):
        """Test successful registration of both fonts."""
        fonts_dir = "fonts"
        
        # Verify font files exist
        regular_path = os.path.join(fonts_dir, "AvenirNext-Regular.ttf")
        bold_path = os.path.join(fonts_dir, "AvenirNext-Bold.ttf")
        
        if not os.path.exists(regular_path) or not os.path.exists(bold_path):
            pytest.skip("Font files not available")
        
        # Register fonts
        FontManager.register_fonts(fonts_dir)
        
        # Verify registration
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        assert "Avenir" in registered_fonts
        assert "AvenirBold" in registered_fonts
        
        # Verify fonts can be retrieved
        avenir = pdfmetrics.getFont("Avenir")
        avenir_bold = pdfmetrics.getFont("AvenirBold")
        assert avenir is not None
        assert avenir_bold is not None
    
    def test_missing_regular_font_file(self):
        """Test error handling when regular font file is missing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create only bold font
            bold_src = "fonts/AvenirNext-Bold.ttf"
            if os.path.exists(bold_src):
                shutil.copy(bold_src, os.path.join(temp_dir, "AvenirNext-Bold.ttf"))
            
            # Attempt to register fonts
            with pytest.raises(FileNotFoundError) as exc_info:
                FontManager.register_fonts(temp_dir)
            
            # Verify error message
            error_msg = str(exc_info.value)
            assert "AvenirNext-Regular.ttf" in error_msg
            assert "not found" in error_msg.lower()
    
    def test_missing_bold_font_file(self):
        """Test error handling when bold font file is missing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create only regular font
            regular_src = "fonts/AvenirNext-Regular.ttf"
            if os.path.exists(regular_src):
                shutil.copy(regular_src, os.path.join(temp_dir, "AvenirNext-Regular.ttf"))
            
            # Attempt to register fonts
            with pytest.raises(FileNotFoundError) as exc_info:
                FontManager.register_fonts(temp_dir)
            
            # Verify error message
            error_msg = str(exc_info.value)
            assert "AvenirNext-Bold.ttf" in error_msg
            assert "not found" in error_msg.lower()
    
    def test_missing_both_font_files(self):
        """Test error handling when both font files are missing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Empty directory - no fonts
            
            # Attempt to register fonts
            with pytest.raises(FileNotFoundError) as exc_info:
                FontManager.register_fonts(temp_dir)
            
            # Verify error message mentions a font file
            error_msg = str(exc_info.value)
            assert "AvenirNext-Regular.ttf" in error_msg or "AvenirNext-Bold.ttf" in error_msg
            assert "not found" in error_msg.lower()
    
    def test_nonexistent_directory(self):
        """Test error handling when fonts directory doesn't exist."""
        nonexistent_dir = "/nonexistent/path/to/fonts"
        
        # Attempt to register fonts
        with pytest.raises(FileNotFoundError) as exc_info:
            FontManager.register_fonts(nonexistent_dir)
        
        # Verify error message
        error_msg = str(exc_info.value)
        assert "not found" in error_msg.lower()
    
    def test_invalid_font_file(self):
        """Test error handling when font file is invalid (not a valid TTF)."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create invalid font files (just text files)
            regular_path = os.path.join(temp_dir, "AvenirNext-Regular.ttf")
            bold_path = os.path.join(temp_dir, "AvenirNext-Bold.ttf")
            
            with open(regular_path, "w") as f:
                f.write("This is not a valid TTF file")
            
            with open(bold_path, "w") as f:
                f.write("This is not a valid TTF file")
            
            # Attempt to register fonts
            with pytest.raises((RuntimeError, Exception)):
                FontManager.register_fonts(temp_dir)
    
    def test_fonts_directory_with_trailing_slash(self):
        """Test that fonts directory path works with trailing slash."""
        fonts_dir = "fonts/"
        
        # Verify font files exist
        regular_path = os.path.join(fonts_dir, "AvenirNext-Regular.ttf")
        bold_path = os.path.join(fonts_dir, "AvenirNext-Bold.ttf")
        
        if not os.path.exists(regular_path) or not os.path.exists(bold_path):
            pytest.skip("Font files not available")
        
        # Register fonts
        FontManager.register_fonts(fonts_dir)
        
        # Verify registration
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        assert "Avenir" in registered_fonts
        assert "AvenirBold" in registered_fonts
    
    def test_relative_fonts_directory(self):
        """Test that relative path to fonts directory works."""
        fonts_dir = "./fonts"
        
        # Verify font files exist
        regular_path = os.path.join(fonts_dir, "AvenirNext-Regular.ttf")
        bold_path = os.path.join(fonts_dir, "AvenirNext-Bold.ttf")
        
        if not os.path.exists(regular_path) or not os.path.exists(bold_path):
            pytest.skip("Font files not available")
        
        # Register fonts
        FontManager.register_fonts(fonts_dir)
        
        # Verify registration
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        assert "Avenir" in registered_fonts
        assert "AvenirBold" in registered_fonts
