"""Unit tests for main entry point.

Tests command-line argument parsing, error handling for invalid inputs,
successful generation flow, and console output.

Requirements: 1.1, 1.3, 1.4, 7.1, 8.1
"""

import os
import sys
import tempfile
import pytest
from unittest.mock import patch, MagicMock
from io import StringIO

from kdp_generator.main import main


class TestMain:
    """Test suite for main entry point."""
    
    def test_missing_arguments(self):
        """Test error handling when command-line arguments are missing."""
        with patch('sys.argv', ['main.py']):
            with patch('sys.stdout', new=StringIO()) as fake_out:
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                assert exc_info.value.code == 1
                output = fake_out.getvalue()
                assert "Usage:" in output
    
    def test_invalid_config_file(self):
        """Test error handling for missing configuration file."""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp_words:
            tmp_words.write(b"WORD1\nWORD2\nWORD3\n")
            tmp_words_path = tmp_words.name
        
        try:
            with patch('sys.argv', ['main.py', 'nonexistent.json', tmp_words_path]):
                with patch('sys.stdout', new=StringIO()) as fake_out:
                    with pytest.raises(SystemExit) as exc_info:
                        main()
                    
                    assert exc_info.value.code == 1
                    output = fake_out.getvalue()
                    assert "Error:" in output
        finally:
            if os.path.exists(tmp_words_path):
                os.unlink(tmp_words_path)
    
    def test_invalid_word_source_file(self):
        """Test error handling for missing word source file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_config:
            tmp_config.write('{"title": "TEST", "grid_size": 10, "words_per_puzzle": 5, "total_puzzles": 1}')
            tmp_config_path = tmp_config.name
        
        try:
            with patch('sys.argv', ['main.py', tmp_config_path, 'nonexistent.txt']):
                with patch('sys.stdout', new=StringIO()) as fake_out:
                    with pytest.raises(SystemExit) as exc_info:
                        main()
                    
                    assert exc_info.value.code == 1
                    output = fake_out.getvalue()
                    assert "Error:" in output
        finally:
            if os.path.exists(tmp_config_path):
                os.unlink(tmp_config_path)
    
    def test_successful_generation_small(self):
        """Test successful PDF generation with small configuration."""
        # Create temporary config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_config:
            tmp_config.write('{"title": "TEST", "grid_size": 10, "words_per_puzzle": 5, "total_puzzles": 2}')
            tmp_config_path = tmp_config.name
        
        # Create temporary word source file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_words:
            tmp_words.write("APPLE\nBANANA\nCHERRY\nDATE\nELDER\nFIG\nGRAPE\n")
            tmp_words_path = tmp_words.name
        
        # Extract topic from filename
        topic = os.path.splitext(os.path.basename(tmp_words_path))[0]
        output_path = f"output/{topic}/TEST_kdp.pdf"
        
        try:
            with patch('sys.argv', ['main.py', tmp_config_path, tmp_words_path]):
                with patch('sys.stdout', new=StringIO()) as fake_out:
                    main()
                    
                    output = fake_out.getvalue()
                    
                    # Verify console output
                    assert "Generating KDP puzzle book..." in output
                    assert "Title: TEST" in output
                    assert "Grid size: 10x10" in output
                    assert "Words per puzzle: 5" in output
                    assert "Total puzzles: 2" in output
                    assert "Creating cover page..." in output
                    assert "Creating instructions page..." in output
                    assert "Generating puzzle 1/2..." in output
                    assert "Generating puzzle 2/2..." in output
                    assert "Creating solution pages..." in output
                    assert "✅ KDP book generated:" in output
                    assert output_path in output
            
            # Verify PDF was created
            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0
            
        finally:
            # Cleanup
            if os.path.exists(tmp_config_path):
                os.unlink(tmp_config_path)
            if os.path.exists(tmp_words_path):
                os.unlink(tmp_words_path)
            if os.path.exists(output_path):
                os.unlink(output_path)
            # Clean up output directory
            output_dir = os.path.dirname(output_path)
            if os.path.exists(output_dir) and not os.listdir(output_dir):
                os.rmdir(output_dir)
    
    def test_console_output_format(self):
        """Test that console output includes all expected information."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_config:
            tmp_config.write('{"title": "TESTBOOK", "grid_size": 8, "words_per_puzzle": 3, "total_puzzles": 1}')
            tmp_config_path = tmp_config.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_words:
            tmp_words.write("CAT\nDOG\nBIRD\n")
            tmp_words_path = tmp_words.name
        
        topic = os.path.splitext(os.path.basename(tmp_words_path))[0]
        output_path = f"output/{topic}/TESTBOOK_kdp.pdf"
        
        try:
            with patch('sys.argv', ['main.py', tmp_config_path, tmp_words_path]):
                with patch('sys.stdout', new=StringIO()) as fake_out:
                    main()
                    
                    output = fake_out.getvalue()
                    
                    # Verify all expected output sections
                    assert "Loading configuration..." in output
                    assert "Generating KDP puzzle book..." in output
                    assert "Loading word source..." in output
                    assert "Registering fonts..." in output
                    assert "Creating cover page..." in output
                    assert "Creating instructions page..." in output
                    assert "Generating puzzle" in output
                    assert "Creating solution pages..." in output
                    assert "Saving PDF..." in output
                    assert "✅ KDP book generated:" in output
                    assert output_path in output
        
        finally:
            if os.path.exists(tmp_config_path):
                os.unlink(tmp_config_path)
            if os.path.exists(tmp_words_path):
                os.unlink(tmp_words_path)
            if os.path.exists(output_path):
                os.unlink(output_path)
            output_dir = os.path.dirname(output_path)
            if os.path.exists(output_dir) and not os.listdir(output_dir):
                os.rmdir(output_dir)
    
    def test_word_resampling_when_insufficient_words(self):
        """Test that generation works when word count is less than words_per_puzzle."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_config:
            # Request 10 words per puzzle but only provide 5 words
            tmp_config.write('{"title": "RESAMPLE", "grid_size": 10, "words_per_puzzle": 10, "total_puzzles": 1}')
            tmp_config_path = tmp_config.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_words:
            tmp_words.write("WORD1\nWORD2\nWORD3\nWORD4\nWORD5\n")
            tmp_words_path = tmp_words.name
        
        topic = os.path.splitext(os.path.basename(tmp_words_path))[0]
        output_path = f"output/{topic}/RESAMPLE_kdp.pdf"
        
        try:
            with patch('sys.argv', ['main.py', tmp_config_path, tmp_words_path]):
                with patch('sys.stdout', new=StringIO()) as fake_out:
                    # Should succeed by resampling words
                    main()
                    
                    output = fake_out.getvalue()
                    assert "✅ KDP book generated:" in output
            
            # Verify PDF was created
            assert os.path.exists(output_path)
            
        finally:
            if os.path.exists(tmp_config_path):
                os.unlink(tmp_config_path)
            if os.path.exists(tmp_words_path):
                os.unlink(tmp_words_path)
            if os.path.exists(output_path):
                os.unlink(output_path)
            output_dir = os.path.dirname(output_path)
            if os.path.exists(output_dir) and not os.listdir(output_dir):
                os.rmdir(output_dir)
