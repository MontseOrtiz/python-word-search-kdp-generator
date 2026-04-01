"""Unit tests for ConfigLoader class."""

import json
import pytest
from pathlib import Path
from kdp_generator.config_loader import ConfigLoader


class TestConfigLoader:
    """Test suite for ConfigLoader class."""
    
    def test_load_valid_config(self, tmp_path):
        """Test loading a valid configuration file."""
        config_data = {
            'title': 'Test Book',
            'grid_size': 15,
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        config_file = tmp_path / 'config.json'
        config_file.write_text(json.dumps(config_data))
        
        result = ConfigLoader.load_config(str(config_file))
        
        assert result == config_data
        assert result['title'] == 'Test Book'
        assert result['grid_size'] == 15
        assert result['words_per_puzzle'] == 20
        assert result['total_puzzles'] == 10
    
    def test_load_config_file_not_found(self):
        """Test loading a non-existent configuration file."""
        with pytest.raises(FileNotFoundError) as exc_info:
            ConfigLoader.load_config('nonexistent.json')
        
        assert "Configuration file 'nonexistent.json' not found" in str(exc_info.value)
    
    def test_load_config_invalid_json(self, tmp_path):
        """Test loading a file with invalid JSON."""
        config_file = tmp_path / 'invalid.json'
        config_file.write_text('{ invalid json }')
        
        with pytest.raises(json.JSONDecodeError) as exc_info:
            ConfigLoader.load_config(str(config_file))
        
        assert "Configuration file contains invalid JSON" in str(exc_info.value)
    
    def test_validate_config_missing_title(self):
        """Test validation fails when title is missing."""
        config = {
            'grid_size': 15,
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration missing required field: title" in str(exc_info.value)
    
    def test_validate_config_missing_grid_size(self):
        """Test validation fails when grid_size is missing."""
        config = {
            'title': 'Test Book',
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration missing required field: grid_size" in str(exc_info.value)
    
    def test_validate_config_missing_words_per_puzzle(self):
        """Test validation fails when words_per_puzzle is missing."""
        config = {
            'title': 'Test Book',
            'grid_size': 15,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration missing required field: words_per_puzzle" in str(exc_info.value)
    
    def test_validate_config_missing_total_puzzles(self):
        """Test validation fails when total_puzzles is missing."""
        config = {
            'title': 'Test Book',
            'grid_size': 15,
            'words_per_puzzle': 20
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration missing required field: total_puzzles" in str(exc_info.value)
    
    def test_validate_config_invalid_title_type(self):
        """Test validation fails when title is not a string."""
        config = {
            'title': 123,
            'grid_size': 15,
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration field 'title' must be of type str" in str(exc_info.value)
    
    def test_validate_config_invalid_grid_size_type(self):
        """Test validation fails when grid_size is not an integer."""
        config = {
            'title': 'Test Book',
            'grid_size': '15',
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration field 'grid_size' must be of type int" in str(exc_info.value)
    
    def test_validate_config_zero_grid_size(self):
        """Test validation fails when grid_size is zero."""
        config = {
            'title': 'Test Book',
            'grid_size': 0,
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration field 'grid_size' must be a positive integer" in str(exc_info.value)
    
    def test_validate_config_negative_grid_size(self):
        """Test validation fails when grid_size is negative."""
        config = {
            'title': 'Test Book',
            'grid_size': -5,
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration field 'grid_size' must be a positive integer" in str(exc_info.value)
    
    def test_validate_config_zero_words_per_puzzle(self):
        """Test validation fails when words_per_puzzle is zero."""
        config = {
            'title': 'Test Book',
            'grid_size': 15,
            'words_per_puzzle': 0,
            'total_puzzles': 10
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration field 'words_per_puzzle' must be a positive integer" in str(exc_info.value)
    
    def test_validate_config_negative_total_puzzles(self):
        """Test validation fails when total_puzzles is negative."""
        config = {
            'title': 'Test Book',
            'grid_size': 15,
            'words_per_puzzle': 20,
            'total_puzzles': -1
        }
        
        with pytest.raises(ValueError) as exc_info:
            ConfigLoader.validate_config(config)
        
        assert "Configuration field 'total_puzzles' must be a positive integer" in str(exc_info.value)
    
    def test_validate_config_all_valid(self):
        """Test validation passes with all valid fields."""
        config = {
            'title': 'Test Book',
            'grid_size': 15,
            'words_per_puzzle': 20,
            'total_puzzles': 10
        }
        
        result = ConfigLoader.validate_config(config)
        assert result is True
    
    def test_load_config_with_extra_fields(self, tmp_path):
        """Test loading config with extra fields (should be allowed)."""
        config_data = {
            'title': 'Test Book',
            'grid_size': 15,
            'words_per_puzzle': 20,
            'total_puzzles': 10,
            'extra_field': 'extra_value'
        }
        config_file = tmp_path / 'config.json'
        config_file.write_text(json.dumps(config_data))
        
        result = ConfigLoader.load_config(str(config_file))
        
        assert result == config_data
        assert result['extra_field'] == 'extra_value'
