"""
Command-line interface tests for KDP Puzzle Generator.

Tests the kdp_generator.py CLI wrapper script.
"""

import os
import sys
import pytest
import subprocess
import tempfile
import shutil
from pathlib import Path


class TestCLI:
    """Tests for command-line interface wrapper."""
    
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
    "title": "CLI TEST",
    "grid_size": 10,
    "words_per_puzzle": 8,
    "total_puzzles": 2
}"""
        with open(config_path, 'w') as f:
            f.write(config_content)
        return config_path
    
    @pytest.fixture
    def sample_word_file(self, temp_output_dir):
        """Create a sample word list file."""
        word_path = os.path.join(temp_output_dir, "test_words.txt")
        words = [
            "RED", "BLUE", "GREEN", "YELLOW", "ORANGE",
            "PURPLE", "PINK", "BROWN", "BLACK", "WHITE"
        ]
        with open(word_path, 'w') as f:
            f.write('\n'.join(words))
        return word_path
    
    def test_basic_usage(self, sample_config_file, sample_word_file):
        """
        Test basic CLI usage: python kdp_generator.py config.json words.txt
        
        Validates: Requirements 7.1, 8.1
        """
        # Run the CLI script
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py', sample_config_file, sample_word_file],
            capture_output=True,
            text=True
        )
        
        # Verify successful execution
        assert result.returncode == 0, f"CLI should exit with code 0, got {result.returncode}"
        
        # Verify output contains expected information
        output = result.stdout
        assert "CLI TEST" in output, "Output should contain book title"
        assert "_kdp.pdf" in output, "Output should contain PDF filename"
        assert "✅" in output or "generated" in output.lower(), "Output should indicate success"
    
    def test_missing_arguments(self):
        """
        Test error handling when arguments are missing.
        
        Validates: Requirements 7.1, 8.1
        """
        # Test with no arguments
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py'],
            capture_output=True,
            text=True
        )
        
        # Should exit with non-zero code
        assert result.returncode != 0, "Should exit with non-zero code when arguments are missing"
        
        # Should output error message
        output = result.stdout + result.stderr
        assert "Error" in output or "usage" in output.lower() or "argument" in output.lower(), \
            "Should output error message about missing arguments"
    
    def test_missing_config_file(self, sample_word_file):
        """
        Test error handling when config file is missing.
        
        Validates: Requirements 7.1
        """
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py', 'nonexistent_config.json', sample_word_file],
            capture_output=True,
            text=True
        )
        
        # Should exit with non-zero code
        assert result.returncode != 0, "Should exit with non-zero code for missing config"
        
        # Should output error message
        output = result.stdout + result.stderr
        assert "Error" in output, "Should output error message"
        assert "config" in output.lower() or "not found" in output.lower(), \
            "Error message should mention config file issue"
    
    def test_missing_word_file(self, sample_config_file):
        """
        Test error handling when word source file is missing.
        
        Validates: Requirements 8.1
        """
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py', sample_config_file, 'nonexistent_words.txt'],
            capture_output=True,
            text=True
        )
        
        # Should exit with non-zero code
        assert result.returncode != 0, "Should exit with non-zero code for missing word file"
        
        # Should output error message
        output = result.stdout + result.stderr
        assert "Error" in output, "Should output error message"
        assert "word" in output.lower() or "not found" in output.lower(), \
            "Error message should mention word file issue"
    
    def test_invalid_config_file(self, temp_output_dir, sample_word_file):
        """
        Test error handling when config file is invalid JSON.
        
        Validates: Requirements 7.1
        """
        # Create invalid JSON config
        invalid_config_path = os.path.join(temp_output_dir, "invalid_config.json")
        with open(invalid_config_path, 'w') as f:
            f.write("{ invalid json content }")
        
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py', invalid_config_path, sample_word_file],
            capture_output=True,
            text=True
        )
        
        # Should exit with non-zero code
        assert result.returncode != 0, "Should exit with non-zero code for invalid config"
        
        # Should output error message
        output = result.stdout + result.stderr
        assert "Error" in output, "Should output error message"
    
    def test_output_format(self, sample_config_file, sample_word_file):
        """
        Test that output matches expected format.
        
        Validates: Requirements 1.4
        """
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py', sample_config_file, sample_word_file],
            capture_output=True,
            text=True
        )
        
        # Verify successful execution
        assert result.returncode == 0, "CLI should execute successfully"
        
        output = result.stdout
        
        # Verify output contains key information
        assert "Title:" in output or "CLI TEST" in output, "Output should show title"
        assert "Grid size:" in output or "10" in output, "Output should show grid size"
        assert "Words per puzzle:" in output or "8" in output, "Output should show words per puzzle"
        assert "Total puzzles:" in output or "2" in output, "Output should show total puzzles"
        
        # Verify output contains file path
        assert "output/" in output, "Output should contain output directory path"
        assert "_kdp.pdf" in output, "Output should contain PDF filename"
    
    def test_with_real_config_and_words(self):
        """
        Test CLI with actual config/book.json and words/animals.txt if they exist.
        
        Validates: Requirements 7.1, 8.1, 1.4
        """
        config_path = "config/book.json"
        word_path = "words/animals.txt"
        
        # Skip if files don't exist
        if not os.path.exists(config_path) or not os.path.exists(word_path):
            pytest.skip("Real config or word files not found")
        
        result = subprocess.run(
            [sys.executable, 'kdp_generator.py', config_path, word_path],
            capture_output=True,
            text=True
        )
        
        # Verify successful execution
        assert result.returncode == 0, f"CLI should execute successfully, got exit code {result.returncode}"
        
        # Verify output
        output = result.stdout
        assert "_kdp.pdf" in output, "Output should contain PDF filename"
        assert "✅" in output or "generated" in output.lower(), "Output should indicate success"
    
    def test_cli_script_is_executable(self):
        """
        Test that kdp_generator.py script is executable.
        
        Validates: Requirements 7.1
        """
        # Check if file exists
        assert os.path.exists('kdp_generator.py'), "CLI script should exist"
        
        # Check if file is executable (on Unix-like systems)
        if os.name != 'nt':  # Not Windows
            import stat
            file_stat = os.stat('kdp_generator.py')
            is_executable = bool(file_stat.st_mode & stat.S_IXUSR)
            assert is_executable, "CLI script should be executable"
    
    def test_cli_script_has_shebang(self):
        """
        Test that kdp_generator.py has proper shebang line.
        
        Validates: Requirements 7.1
        """
        with open('kdp_generator.py', 'r') as f:
            first_line = f.readline().strip()
        
        assert first_line.startswith('#!'), "CLI script should have shebang line"
        assert 'python' in first_line.lower(), "Shebang should reference python"
    
    def test_help_or_usage_information(self):
        """
        Test that CLI provides help or usage information.
        
        This is a best practice test - not strictly required by spec.
        """
        # Try common help flags
        for flag in ['-h', '--help']:
            result = subprocess.run(
                [sys.executable, 'kdp_generator.py', flag],
                capture_output=True,
                text=True
            )
            
            # If help is implemented, it should show usage information
            # If not implemented, it will show an error (which is also acceptable)
            output = result.stdout + result.stderr
            
            # Just verify the script doesn't crash
            assert result.returncode in [0, 1, 2], \
                f"Script should handle {flag} flag gracefully"
