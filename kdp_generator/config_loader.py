"""Configuration loading and validation for KDP Puzzle Generator.

This module handles loading JSON configuration files and validating that all
required fields are present with correct types and values.

Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7
"""

import json
from pathlib import Path
from typing import Any


class ConfigLoader:
    """Loads and validates JSON configuration files."""
    
    REQUIRED_FIELDS = {
        'title': str,
        'grid_size': int,
        'words_per_puzzle': int,
        'total_puzzles': int
    }
    
    @staticmethod
    def load_config(file_path: str) -> dict[str, Any]:
        """Load configuration from JSON file.
        
        Args:
            file_path: Path to JSON configuration file
            
        Returns:
            Dictionary containing configuration parameters
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
            ValueError: If required fields are missing or invalid
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file '{file_path}' not found")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                config = json.load(f)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Configuration file contains invalid JSON: {e.msg}",
                e.doc,
                e.pos
            )
        
        ConfigLoader.validate_config(config)
        return config
    
    @staticmethod
    def validate_config(config: dict[str, Any]) -> bool:
        """Validate that all required fields are present and valid.
        
        Required fields:
        - title: str
        - grid_size: int (positive)
        - words_per_puzzle: int (positive)
        - total_puzzles: int (positive)
        
        Args:
            config: Configuration dictionary to validate
        
        Returns:
            True if valid
            
        Raises:
            ValueError: If required fields are missing or invalid
        """
        # Check for missing required fields
        for field_name, field_type in ConfigLoader.REQUIRED_FIELDS.items():
            if field_name not in config:
                raise ValueError(f"Configuration missing required field: {field_name}")
            
            # Check field type
            if not isinstance(config[field_name], field_type):
                raise ValueError(
                    f"Configuration field '{field_name}' must be of type {field_type.__name__}"
                )
        
        # Validate numeric fields are positive integers
        numeric_fields = ['grid_size', 'words_per_puzzle', 'total_puzzles']
        for field_name in numeric_fields:
            value = config[field_name]
            if value <= 0:
                raise ValueError(
                    f"Configuration field '{field_name}' must be a positive integer"
                )
        
        return True
