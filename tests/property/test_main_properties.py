"""Property-based tests for main entry point.

Tests console output property.

Requirements: 1.4
"""

import os
import sys
import tempfile
import pytest
from hypothesis import given, settings, strategies as st
from unittest.mock import patch
from io import StringIO

from kdp_generator.main import main


# Feature: kdp-puzzle-generator, Property 5: Console Output
@given(
    title=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Nd'))),
    grid_size=st.integers(min_value=8, max_value=15),
    words_per_puzzle=st.integers(min_value=3, max_value=10),
    total_puzzles=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=100)
def test_console_output_property(title, grid_size, words_per_puzzle, total_puzzles):
    """
    Property 5: Console Output
    
    For any successful generation, the system SHALL output the generated PDF
    file path to the console.
    
    **Validates: Requirements 1.4**
    """
    # Create temporary config file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_config:
        config_content = f'{{"title": "{title}", "grid_size": {grid_size}, "words_per_puzzle": {words_per_puzzle}, "total_puzzles": {total_puzzles}}}'
        tmp_config.write(config_content)
        tmp_config_path = tmp_config.name
    
    # Create temporary word source file with enough words
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_words:
        # Generate enough words to satisfy words_per_puzzle requirement
        for i in range(max(words_per_puzzle, 10)):
            word = f"WORD{i:03d}"[:grid_size]  # Ensure word fits in grid
            tmp_words.write(f"{word}\n")
        tmp_words_path = tmp_words.name
    
    topic = os.path.splitext(os.path.basename(tmp_words_path))[0]
    output_path = f"output/{topic}/{title}_kdp.pdf"
    
    try:
        with patch('sys.argv', ['main.py', tmp_config_path, tmp_words_path]):
            with patch('sys.stdout', new=StringIO()) as fake_out:
                main()
                
                output = fake_out.getvalue()
                
                # Verify console output contains the file path
                assert output_path in output, \
                    f"Expected output path '{output_path}' not found in console output"
                
                # Verify success indicator
                assert "✅" in output or "KDP book generated" in output, \
                    "Success message not found in console output"
        
        # Verify PDF was actually created
        assert os.path.exists(output_path), \
            f"PDF file was not created at {output_path}"
        
    finally:
        # Cleanup
        if os.path.exists(tmp_config_path):
            os.unlink(tmp_config_path)
        if os.path.exists(tmp_words_path):
            os.unlink(tmp_words_path)
        if os.path.exists(output_path):
            os.unlink(output_path)
        output_dir = os.path.dirname(output_path)
        if os.path.exists(output_dir) and not os.listdir(output_dir):
            os.rmdir(output_dir)
