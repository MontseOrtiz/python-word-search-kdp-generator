"""
End-to-end integration tests for KDP Puzzle Generator.

Tests the complete workflow from configuration loading to PDF generation.
"""

import os
import pytest
import tempfile
import shutil
from pathlib import Path
from PyPDF2 import PdfReader

from kdp_generator.main import main
from kdp_generator.config_loader import ConfigLoader
from kdp_generator.word_loader import WordLoader
from kdp_generator.output_manager import OutputManager


class TestEndToEnd:
    """End-to-end integration tests for complete PDF generation."""
    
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
    "title": "TEST PUZZLES",
    "grid_size": 10,
    "words_per_puzzle": 10,
    "total_puzzles": 3
}"""
        with open(config_path, 'w') as f:
            f.write(config_content)
        return config_path
    
    @pytest.fixture
    def sample_word_file(self, temp_output_dir):
        """Create a sample word list file."""
        word_path = os.path.join(temp_output_dir, "test_words.txt")
        words = [
            "CAT", "DOG", "BIRD", "FISH", "MOUSE",
            "HORSE", "COW", "PIG", "SHEEP", "GOAT",
            "DUCK", "HEN", "ROOSTER", "TURKEY", "RABBIT"
        ]
        with open(word_path, 'w') as f:
            f.write('\n'.join(words))
        return word_path
    
    def test_complete_pdf_generation(self, sample_config_file, sample_word_file, temp_output_dir, monkeypatch, capsys):
        """
        Test complete PDF generation workflow.
        
        Validates:
        - PDF can be generated successfully
        - PDF can be opened and is not corrupted
        - Page count matches expected (1 cover + 1 instructions + N puzzles + N solutions)
        - File is saved to correct location
        - Console output contains file path
        """
        # Change output directory to temp directory
        original_output_dir = "output"
        test_output_dir = os.path.join(temp_output_dir, "output")
        
        # Patch the output directory in OutputManager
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
        
        # Capture console output
        captured = capsys.readouterr()
        
        # Verify console output contains file path
        assert "TEST_PUZZLES_kdp.pdf" in captured.out, "Console output should contain PDF filename"
        
        # Verify PDF file was created
        expected_pdf_path = os.path.join(test_output_dir, "test_words", "TEST_PUZZLES_kdp.pdf")
        assert os.path.exists(expected_pdf_path), f"PDF file should exist at {expected_pdf_path}"
        
        # Verify PDF can be opened and is not corrupted
        try:
            pdf_reader = PdfReader(expected_pdf_path)
            num_pages = len(pdf_reader.pages)
        except Exception as e:
            pytest.fail(f"PDF is corrupted or cannot be opened: {e}")
        
        # Verify page count matches expected
        # Expected: 1 cover + 1 instructions + 3 puzzles + 3 solutions = 8 pages
        expected_pages = 1 + 1 + 3 + 3
        assert num_pages == expected_pages, f"Expected {expected_pages} pages, got {num_pages}"
        
        # Verify file size is reasonable (should be > 0 and < 10MB for 3 puzzles)
        file_size = os.path.getsize(expected_pdf_path)
        assert file_size > 0, "PDF file should not be empty"
        assert file_size < 10 * 1024 * 1024, "PDF file should be less than 10MB for 3 puzzles"
    
    def test_with_real_config_and_words(self, capsys):
        """
        Test with actual config/book.json and words/animals.txt if they exist.
        
        This test validates the system works with real-world configuration.
        """
        config_path = "config/book.json"
        word_path = "words/animals.txt"
        
        # Skip if files don't exist
        if not os.path.exists(config_path) or not os.path.exists(word_path):
            pytest.skip("Real config or word files not found")
        
        # Load config to determine expected output
        config = ConfigLoader.load_config(config_path)
        total_puzzles = config['total_puzzles']
        
        # Run generation (this will use real output directory)
        import sys
        original_argv = sys.argv
        try:
            sys.argv = ['kdp_generator.py', config_path, word_path]
            main()
        finally:
            sys.argv = original_argv
        
        # Capture console output
        captured = capsys.readouterr()
        
        # Verify console output
        assert "_kdp.pdf" in captured.out, "Console output should contain PDF filename"
        
        # Extract output path from console
        output_lines = captured.out.strip().split('\n')
        pdf_path = None
        for line in output_lines:
            if "_kdp.pdf" in line:
                # Extract path from line like "✅ KDP book generated: output/animals/ANIMALES_kdp.pdf"
                if ":" in line:
                    pdf_path = line.split(":", 1)[1].strip()
                else:
                    pdf_path = line.strip()
                break
        
        assert pdf_path is not None, "Could not find PDF path in console output"
        
        # Verify PDF exists
        assert os.path.exists(pdf_path), f"PDF file should exist at {pdf_path}"
        
        # Verify PDF structure
        try:
            pdf_reader = PdfReader(pdf_path)
            num_pages = len(pdf_reader.pages)
        except Exception as e:
            pytest.fail(f"PDF is corrupted or cannot be opened: {e}")
        
        # Verify page count
        expected_pages = 1 + 1 + total_puzzles + total_puzzles
        assert num_pages == expected_pages, f"Expected {expected_pages} pages, got {num_pages}"
    
    def test_error_handling_missing_config(self, sample_word_file, capsys):
        """Test error handling when configuration file is missing."""
        import sys
        original_argv = sys.argv
        
        try:
            sys.argv = ['kdp_generator.py', 'nonexistent_config.json', sample_word_file]
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            # Verify non-zero exit code
            assert exc_info.value.code != 0, "Should exit with non-zero code for missing config"
            
            # Verify error message
            captured = capsys.readouterr()
            assert "Error" in captured.out or "Error" in captured.err, "Should output error message"
        finally:
            sys.argv = original_argv
    
    def test_error_handling_missing_words(self, sample_config_file, capsys):
        """Test error handling when word source file is missing."""
        import sys
        original_argv = sys.argv
        
        try:
            sys.argv = ['kdp_generator.py', sample_config_file, 'nonexistent_words.txt']
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            # Verify non-zero exit code
            assert exc_info.value.code != 0, "Should exit with non-zero code for missing words"
            
            # Verify error message
            captured = capsys.readouterr()
            assert "Error" in captured.out or "Error" in captured.err, "Should output error message"
        finally:
            sys.argv = original_argv
