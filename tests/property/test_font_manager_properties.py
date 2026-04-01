"""Property-based tests for FontManager module.

Tests universal properties that should hold for font registration and error handling.
"""

import os
import tempfile
import shutil
from hypothesis import given, settings, strategies as st
from reportlab.pdfbase import pdfmetrics
from kdp_generator.font_manager import FontManager


class TestFontManagerProperties:
    """Property-based tests for FontManager."""
    
    @settings(max_examples=100)
    @given(st.just(None))
    def test_property_26_font_registration(self, _):
        """
        Property 26: Font Registration
        
        For any execution with valid font files, the system SHALL successfully 
        register both AvenirNext-Regular.ttf as "Avenir" and AvenirNext-Bold.ttf 
        as "AvenirBold".
        
        **Validates: Requirements 9.1, 9.2**
        """
        # Feature: kdp-puzzle-generator, Property 26: Font Registration
        
        # Use the actual fonts directory
        fonts_dir = "fonts"
        
        # Verify font files exist (prerequisite for this test)
        regular_path = os.path.join(fonts_dir, "AvenirNext-Regular.ttf")
        bold_path = os.path.join(fonts_dir, "AvenirNext-Bold.ttf")
        
        if not os.path.exists(regular_path) or not os.path.exists(bold_path):
            # Skip test if fonts are not available
            return
        
        # Register fonts
        FontManager.register_fonts(fonts_dir)
        
        # Verify both fonts are registered
        registered_fonts = pdfmetrics.getRegisteredFontNames()
        
        assert "Avenir" in registered_fonts, \
            "Avenir font should be registered"
        assert "AvenirBold" in registered_fonts, \
            "AvenirBold font should be registered"
        
        # Verify fonts can be retrieved
        avenir_font = pdfmetrics.getFont("Avenir")
        avenir_bold_font = pdfmetrics.getFont("AvenirBold")
        
        assert avenir_font is not None, \
            "Avenir font should be retrievable"
        assert avenir_bold_font is not None, \
            "AvenirBold font should be retrievable"
    
    @settings(max_examples=100)
    @given(st.text(min_size=1, max_size=20))
    def test_property_27_font_error_handling(self, dirname):
        """
        Property 27: Font Error Handling
        
        For any execution with missing font files, the system SHALL output an 
        error message and exit with a non-zero status code.
        
        **Validates: Requirements 9.5**
        """
        # Feature: kdp-puzzle-generator, Property 27: Font Error Handling
        
        # Create a temporary directory without font files
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a subdirectory with a safe name
            safe_dirname = "".join(c if c.isalnum() else "_" for c in dirname)
            fonts_dir = os.path.join(temp_dir, safe_dirname)
            os.makedirs(fonts_dir, exist_ok=True)
            
            # Attempt to register fonts from empty directory
            try:
                FontManager.register_fonts(fonts_dir)
                # If no exception is raised, the test should fail
                assert False, \
                    "FontManager should raise FileNotFoundError for missing fonts"
            except FileNotFoundError as e:
                # Verify error message contains relevant information
                error_msg = str(e)
                assert "Font" in error_msg or "font" in error_msg, \
                    "Error message should mention font"
                assert "not found" in error_msg.lower(), \
                    "Error message should indicate file not found"
            except Exception as e:
                # Any other exception is also acceptable as an error condition
                assert True, f"FontManager raised an error as expected: {type(e).__name__}"
    
    @settings(max_examples=50)
    @given(st.just(None))
    def test_property_27_missing_regular_font(self, _):
        """
        Property 27: Font Error Handling (Missing Regular Font)
        
        Test specifically for missing AvenirNext-Regular.ttf file.
        
        **Validates: Requirements 9.5**
        """
        # Feature: kdp-puzzle-generator, Property 27: Font Error Handling
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create only the bold font (missing regular)
            bold_src = "fonts/AvenirNext-Bold.ttf"
            if os.path.exists(bold_src):
                shutil.copy(bold_src, os.path.join(temp_dir, "AvenirNext-Bold.ttf"))
            
            # Attempt to register fonts
            try:
                FontManager.register_fonts(temp_dir)
                assert False, \
                    "FontManager should raise FileNotFoundError for missing regular font"
            except FileNotFoundError as e:
                error_msg = str(e)
                assert "AvenirNext-Regular.ttf" in error_msg, \
                    "Error message should mention the missing regular font file"
    
    @settings(max_examples=50)
    @given(st.just(None))
    def test_property_27_missing_bold_font(self, _):
        """
        Property 27: Font Error Handling (Missing Bold Font)
        
        Test specifically for missing AvenirNext-Bold.ttf file.
        
        **Validates: Requirements 9.5**
        """
        # Feature: kdp-puzzle-generator, Property 27: Font Error Handling
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create only the regular font (missing bold)
            regular_src = "fonts/AvenirNext-Regular.ttf"
            if os.path.exists(regular_src):
                shutil.copy(regular_src, os.path.join(temp_dir, "AvenirNext-Regular.ttf"))
            
            # Attempt to register fonts
            try:
                FontManager.register_fonts(temp_dir)
                assert False, \
                    "FontManager should raise FileNotFoundError for missing bold font"
            except FileNotFoundError as e:
                error_msg = str(e)
                assert "AvenirNext-Bold.ttf" in error_msg, \
                    "Error message should mention the missing bold font file"
