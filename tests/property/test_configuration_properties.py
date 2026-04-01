"""Property-based tests for configuration validation.

This module contains property-based tests using Hypothesis to verify
configuration validation properties across a wide range of inputs.
"""

import json
import tempfile
import os
from hypothesis import given, settings, strategies as st
from pathlib import Path
from kdp_generator.config_loader import ConfigLoader


# Feature: kdp-puzzle-generator, Property 22: Configuration Completeness
# Validates: Requirements 7.3, 7.4, 7.5, 7.6
@given(
    title=st.text(min_size=1, max_size=100),
    grid_size=st.integers(min_value=1, max_value=50),
    words_per_puzzle=st.integers(min_value=1, max_value=100),
    total_puzzles=st.integers(min_value=1, max_value=200)
)
@settings(max_examples=100)
def test_property_22_configuration_completeness(
    title, grid_size, words_per_puzzle, total_puzzles
):
    """
    Property 22: Configuration Completeness
    
    For any valid configuration file, it SHALL contain all required fields:
    title (string), grid_size (positive integer), words_per_puzzle (positive integer),
    and total_puzzles (positive integer).
    
    **Validates: Requirements 7.3, 7.4, 7.5, 7.6**
    """
    # Generate a valid configuration with all required fields
    config_data = {
        'title': title,
        'grid_size': grid_size,
        'words_per_puzzle': words_per_puzzle,
        'total_puzzles': total_puzzles
    }
    
    # Create a temporary file for this test iteration
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config_data, f)
        config_file_path = f.name
    
    try:
        # Load and validate the configuration
        loaded_config = ConfigLoader.load_config(config_file_path)
        
        # Verify all required fields are present
        assert 'title' in loaded_config, "Configuration must contain 'title' field"
        assert 'grid_size' in loaded_config, "Configuration must contain 'grid_size' field"
        assert 'words_per_puzzle' in loaded_config, "Configuration must contain 'words_per_puzzle' field"
        assert 'total_puzzles' in loaded_config, "Configuration must contain 'total_puzzles' field"
        
        # Verify field types
        assert isinstance(loaded_config['title'], str), "title must be a string"
        assert isinstance(loaded_config['grid_size'], int), "grid_size must be an integer"
        assert isinstance(loaded_config['words_per_puzzle'], int), "words_per_puzzle must be an integer"
        assert isinstance(loaded_config['total_puzzles'], int), "total_puzzles must be an integer"
        
        # Verify numeric fields are positive
        assert loaded_config['grid_size'] > 0, "grid_size must be positive"
        assert loaded_config['words_per_puzzle'] > 0, "words_per_puzzle must be positive"
        assert loaded_config['total_puzzles'] > 0, "total_puzzles must be positive"
        
        # Verify values match what was written
        assert loaded_config['title'] == title
        assert loaded_config['grid_size'] == grid_size
        assert loaded_config['words_per_puzzle'] == words_per_puzzle
        assert loaded_config['total_puzzles'] == total_puzzles
    finally:
        # Clean up the temporary file
        if os.path.exists(config_file_path):
            os.unlink(config_file_path)


# Feature: kdp-puzzle-generator, Property 23: Configuration Error Handling
# Validates: Requirements 7.7
@given(
    st.one_of(
        # Missing required fields
        st.fixed_dictionaries({
            'title': st.text(min_size=1),
            # Missing grid_size, words_per_puzzle, total_puzzles
        }),
        st.fixed_dictionaries({
            'grid_size': st.integers(min_value=1),
            # Missing title, words_per_puzzle, total_puzzles
        }),
        st.fixed_dictionaries({
            'title': st.text(min_size=1),
            'grid_size': st.integers(min_value=1),
            # Missing words_per_puzzle, total_puzzles
        }),
        # Invalid field types
        st.fixed_dictionaries({
            'title': st.integers(),  # Should be string
            'grid_size': st.integers(min_value=1),
            'words_per_puzzle': st.integers(min_value=1),
            'total_puzzles': st.integers(min_value=1)
        }),
        st.fixed_dictionaries({
            'title': st.text(min_size=1),
            'grid_size': st.text(),  # Should be int
            'words_per_puzzle': st.integers(min_value=1),
            'total_puzzles': st.integers(min_value=1)
        }),
        # Invalid values (non-positive integers)
        st.fixed_dictionaries({
            'title': st.text(min_size=1),
            'grid_size': st.integers(max_value=0),  # Should be positive
            'words_per_puzzle': st.integers(min_value=1),
            'total_puzzles': st.integers(min_value=1)
        }),
        st.fixed_dictionaries({
            'title': st.text(min_size=1),
            'grid_size': st.integers(min_value=1),
            'words_per_puzzle': st.integers(max_value=0),  # Should be positive
            'total_puzzles': st.integers(min_value=1)
        }),
        st.fixed_dictionaries({
            'title': st.text(min_size=1),
            'grid_size': st.integers(min_value=1),
            'words_per_puzzle': st.integers(min_value=1),
            'total_puzzles': st.integers(max_value=0)  # Should be positive
        })
    )
)
@settings(max_examples=100)
def test_property_23_configuration_error_handling(invalid_config):
    """
    Property 23: Configuration Error Handling
    
    For any invalid or missing configuration file, the system SHALL output
    an error message and exit with a non-zero status code.
    
    **Validates: Requirements 7.7**
    """
    # Create a temporary file with invalid configuration
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(invalid_config, f)
        config_file_path = f.name
    
    try:
        # Attempt to load the invalid configuration
        # This should raise an exception (ValueError for validation errors)
        try:
            ConfigLoader.load_config(config_file_path)
            # If we reach here, the validation failed to catch the error
            assert False, f"ConfigLoader should have raised an exception for invalid config: {invalid_config}"
        except (ValueError, json.JSONDecodeError, FileNotFoundError) as e:
            # Expected behavior: an exception is raised with an error message
            assert str(e), "Error message should not be empty"
            # Verify the error message is descriptive
            assert len(str(e)) > 0, "Error message should be descriptive"
    finally:
        # Clean up the temporary file
        if os.path.exists(config_file_path):
            os.unlink(config_file_path)


def test_property_23_missing_file_error_handling():
    """
    Property 23: Configuration Error Handling (Missing File)
    
    For any missing configuration file, the system SHALL raise FileNotFoundError
    with an appropriate error message.
    
    **Validates: Requirements 7.7**
    """
    # Use a path that definitely doesn't exist
    non_existent_path = "/tmp/nonexistent_config_file_12345.json"
    
    try:
        ConfigLoader.load_config(non_existent_path)
        # If we reach here, the validation failed to catch the missing file
        assert False, "ConfigLoader should have raised FileNotFoundError for missing file"
    except FileNotFoundError as e:
        # Expected behavior: FileNotFoundError is raised with an error message
        assert str(e), "Error message should not be empty"
        assert "not found" in str(e).lower(), "Error message should mention file not found"


def test_property_23_invalid_json_error_handling():
    """
    Property 23: Configuration Error Handling (Invalid JSON)
    
    For any configuration file with invalid JSON, the system SHALL raise
    JSONDecodeError with an appropriate error message.
    
    **Validates: Requirements 7.7**
    """
    # Create a temporary file with invalid JSON
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write("{invalid json content")
        config_file_path = f.name
    
    try:
        ConfigLoader.load_config(config_file_path)
        # If we reach here, the validation failed to catch the invalid JSON
        assert False, "ConfigLoader should have raised JSONDecodeError for invalid JSON"
    except json.JSONDecodeError as e:
        # Expected behavior: JSONDecodeError is raised with an error message
        assert str(e), "Error message should not be empty"
    finally:
        # Clean up the temporary file
        if os.path.exists(config_file_path):
            os.unlink(config_file_path)
