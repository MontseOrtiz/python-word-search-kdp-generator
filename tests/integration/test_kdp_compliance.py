"""
KDP compliance tests for PDF output.

Tests that generated PDFs meet Kindle Direct Publishing requirements.
"""

import os
import pytest
import tempfile
import shutil
from PyPDF2 import PdfReader

from kdp_generator.main import main


class TestKDPCompliance:
    """Tests for KDP publishing requirements compliance."""
    
    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory for tests."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        # Cleanup after test
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_config_file(self, temp_output_dir):
        """Create a sample configuration file."""
        config_path = os.path.join(temp_output_dir, "test_config.json")
        config_content = """{
    "title": "KDP TEST",
    "grid_size": 15,
    "words_per_puzzle": 15,
    "total_puzzles": 5
}"""
        with open(config_path, 'w') as f:
            f.write(config_content)
        return config_path
    
    @pytest.fixture
    def sample_word_file(self, temp_output_dir):
        """Create a sample word list file."""
        word_path = os.path.join(temp_output_dir, "test_words.txt")
        words = [
            "APPLE", "BANANA", "CHERRY", "DATE", "ELDERBERRY",
            "FIG", "GRAPE", "HONEYDEW", "KIWI", "LEMON",
            "MANGO", "NECTARINE", "ORANGE", "PAPAYA", "QUINCE",
            "RASPBERRY", "STRAWBERRY", "TANGERINE", "UVA", "VANILLA"
        ]
        with open(word_path, 'w') as f:
            f.write('\n'.join(words))
        return word_path
    
    @pytest.fixture
    def generated_pdf(self, sample_config_file, sample_word_file, temp_output_dir, monkeypatch):
        """Generate a PDF for testing."""
        test_output_dir = os.path.join(temp_output_dir, "output")
        
        # Patch the output directory
        def mock_create_output_path(topic, title):
            """Mock output path creation to use temp directory."""
            topic_dir = os.path.join(test_output_dir, topic)
            os.makedirs(topic_dir, exist_ok=True)
            filename = f"{title.replace(' ', '_')}_kdp.pdf"
            return os.path.join(topic_dir, filename)
        
        monkeypatch.setattr(
            "kdp_generator.main.OutputManager.create_output_path",
            staticmethod(mock_create_output_path)
        )
        
        # Run the main function
        import sys
        original_argv = sys.argv
        try:
            sys.argv = ['kdp_generator.py', sample_config_file, sample_word_file]
            main()
        finally:
            sys.argv = original_argv
        
        # Return path to generated PDF
        pdf_path = os.path.join(test_output_dir, "test_words", "KDP_TEST_kdp.pdf")
        return pdf_path
    
    def test_page_dimensions_meet_kdp_requirements(self, generated_pdf):
        """
        Test that all pages have letter size dimensions (8.5" x 11").
        
        KDP requires consistent page dimensions. Letter size is 612 x 792 points.
        
        Validates: Requirements 1.2
        """
        pdf_reader = PdfReader(generated_pdf)
        
        # Letter size in points (1 inch = 72 points)
        expected_width = 612  # 8.5 inches
        expected_height = 792  # 11 inches
        
        # Allow small tolerance for floating point precision
        tolerance = 1.0
        
        for page_num, page in enumerate(pdf_reader.pages, start=1):
            # Get page dimensions
            media_box = page.mediabox
            width = float(media_box.width)
            height = float(media_box.height)
            
            # Verify dimensions
            assert abs(width - expected_width) < tolerance, \
                f"Page {page_num} width {width} does not match letter size {expected_width}"
            assert abs(height - expected_height) < tolerance, \
                f"Page {page_num} height {height} does not match letter size {expected_height}"
    
    def test_fonts_are_embedded(self, generated_pdf):
        """
        Test that fonts are properly embedded in the PDF.
        
        KDP requires fonts to be embedded to ensure consistent rendering.
        
        Validates: Requirements 9.1, 9.2
        """
        pdf_reader = PdfReader(generated_pdf)
        
        # Check if any page has font information
        has_fonts = False
        for page in pdf_reader.pages:
            if '/Font' in page.get('/Resources', {}):
                has_fonts = True
                break
        
        assert has_fonts, "PDF should contain embedded fonts"
        
        # Note: PyPDF2 has limited font inspection capabilities
        # For production, consider using more advanced PDF libraries like pikepdf
        # to verify font embedding details
    
    def test_file_size_is_reasonable(self, generated_pdf):
        """
        Test that file size is reasonable for the content.
        
        KDP has file size limits. For a 5-puzzle book, the file should be
        well under the limit (typically several MB).
        
        Validates: General KDP compliance
        """
        file_size = os.path.getsize(generated_pdf)
        
        # File should not be empty
        assert file_size > 0, "PDF file should not be empty"
        
        # File should be reasonable size for 5 puzzles
        # Typical size: 10-500 KB per puzzle page
        # 5 puzzles = 1 cover + 1 instructions + 5 puzzles + 5 solutions = 12 pages
        # Expected: 50 KB - 10 MB (ReportLab generates efficient PDFs)
        min_size = 10 * 1024  # 10 KB (very conservative minimum)
        max_size = 10 * 1024 * 1024  # 10 MB (generous maximum)
        
        assert file_size >= min_size, f"File size {file_size} bytes seems too small"
        assert file_size <= max_size, f"File size {file_size} bytes seems too large"
    
    def test_pdf_version_compatibility(self, generated_pdf):
        """
        Test that PDF version is compatible with KDP.
        
        KDP accepts PDF 1.3 and higher. ReportLab typically generates PDF 1.4.
        
        Validates: General KDP compliance
        """
        with open(generated_pdf, 'rb') as f:
            # Read first line to get PDF version
            first_line = f.readline().decode('latin-1').strip()
        
        # PDF version should be in format %PDF-1.x
        assert first_line.startswith('%PDF-'), "File should start with PDF header"
        
        # Extract version number
        version_str = first_line.replace('%PDF-', '')
        version_parts = version_str.split('.')
        
        assert len(version_parts) == 2, "PDF version should have major.minor format"
        
        major_version = int(version_parts[0])
        minor_version = int(version_parts[1])
        
        # KDP accepts PDF 1.3 and higher
        assert major_version >= 1, "PDF major version should be at least 1"
        if major_version == 1:
            assert minor_version >= 3, "PDF 1.x version should be at least 1.3"
    
    def test_pdf_is_not_corrupted(self, generated_pdf):
        """
        Test that PDF can be opened and read without errors.
        
        A corrupted PDF will be rejected by KDP.
        
        Validates: General KDP compliance
        """
        try:
            pdf_reader = PdfReader(generated_pdf)
            
            # Try to access all pages
            num_pages = len(pdf_reader.pages)
            assert num_pages > 0, "PDF should have at least one page"
            
            # Try to read each page
            for page_num, page in enumerate(pdf_reader.pages, start=1):
                # Access page properties to ensure it's readable
                _ = page.mediabox
                _ = page.get('/Resources', {})
            
        except Exception as e:
            pytest.fail(f"PDF is corrupted or cannot be read: {e}")
    
    def test_pdf_has_correct_structure(self, generated_pdf):
        """
        Test that PDF has the expected structure for KDP.
        
        Validates: Requirements 1.1
        """
        pdf_reader = PdfReader(generated_pdf)
        
        # Expected: 1 cover + 1 instructions + 5 puzzles + 5 solutions = 12 pages
        expected_pages = 12
        actual_pages = len(pdf_reader.pages)
        
        assert actual_pages == expected_pages, \
            f"Expected {expected_pages} pages, got {actual_pages}"
    
    def test_no_security_restrictions(self, generated_pdf):
        """
        Test that PDF has no security restrictions.
        
        KDP requires PDFs without password protection or printing restrictions.
        
        Validates: General KDP compliance
        """
        pdf_reader = PdfReader(generated_pdf)
        
        # Check if PDF is encrypted
        assert not pdf_reader.is_encrypted, "PDF should not be encrypted for KDP"
    
    def test_pdf_metadata(self, generated_pdf):
        """
        Test that PDF has appropriate metadata.
        
        While not strictly required, metadata helps with PDF management.
        
        Validates: General best practices
        """
        pdf_reader = PdfReader(generated_pdf)
        
        # Check if metadata exists
        metadata = pdf_reader.metadata
        
        # Metadata should exist (even if minimal)
        assert metadata is not None, "PDF should have metadata"
        
        # Check for title if present
        if metadata.title:
            assert len(metadata.title) > 0, "PDF title should not be empty if present"
