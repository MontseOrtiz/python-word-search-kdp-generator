"""Unit tests for OutputManager module.

Tests specific examples and edge cases for output path generation and directory creation.
"""

import os
import shutil
import pytest
from kdp_generator.output_manager import OutputManager


class TestOutputManager:
    """Unit tests for OutputManager class."""
    
    def setup_method(self):
        """Clean up output directory before each test."""
        if os.path.exists("output"):
            shutil.rmtree("output")
    
    def teardown_method(self):
        """Clean up output directory after each test."""
        if os.path.exists("output"):
            shutil.rmtree("output")
    
    def test_create_output_path_basic(self):
        """Test basic output path generation."""
        topic = "animals"
        title = "ANIMALES"
        
        output_path = OutputManager.create_output_path(topic, title)
        
        expected = os.path.join("output", "animals", "ANIMALES_kdp.pdf")
        assert output_path == expected
    
    def test_create_output_path_with_spaces(self):
        """Test output path generation with spaces in title."""
        topic = "animals"
        title = "ANIMAL PUZZLES"
        
        output_path = OutputManager.create_output_path(topic, title)
        
        expected = os.path.join("output", "animals", "ANIMAL PUZZLES_kdp.pdf")
        assert output_path == expected
    
    def test_create_output_path_with_numbers(self):
        """Test output path generation with numbers."""
        topic = "numbers123"
        title = "PUZZLE BOOK 2024"
        
        output_path = OutputManager.create_output_path(topic, title)
        
        expected = os.path.join("output", "numbers123", "PUZZLE BOOK 2024_kdp.pdf")
        assert output_path == expected
    
    def test_create_output_path_creates_directory(self):
        """Test that create_output_path creates the directory structure."""
        topic = "test_topic"
        title = "TEST_TITLE"
        
        # Verify directory doesn't exist
        assert not os.path.exists("output")
        
        output_path = OutputManager.create_output_path(topic, title)
        
        # Verify directory was created
        assert os.path.exists("output")
        assert os.path.isdir("output")
        assert os.path.exists(os.path.join("output", topic))
        assert os.path.isdir(os.path.join("output", topic))
    
    def test_create_output_path_existing_directory(self):
        """Test that create_output_path works when directory already exists."""
        topic = "existing"
        title = "TITLE"
        
        # Create the directory first
        os.makedirs(os.path.join("output", topic))
        
        # Should not raise an error
        output_path = OutputManager.create_output_path(topic, title)
        
        expected = os.path.join("output", "existing", "TITLE_kdp.pdf")
        assert output_path == expected
    
    def test_ensure_directory_creates_single_level(self):
        """Test ensure_directory creates a single-level directory."""
        path = "output"
        
        assert not os.path.exists(path)
        
        OutputManager.ensure_directory(path)
        
        assert os.path.exists(path)
        assert os.path.isdir(path)
    
    def test_ensure_directory_creates_nested_levels(self):
        """Test ensure_directory creates nested directories."""
        path = os.path.join("output", "topic", "subtopic")
        
        assert not os.path.exists(path)
        
        OutputManager.ensure_directory(path)
        
        assert os.path.exists(path)
        assert os.path.isdir(path)
        assert os.path.exists("output")
        assert os.path.exists(os.path.join("output", "topic"))
    
    def test_ensure_directory_existing_directory(self):
        """Test ensure_directory doesn't fail when directory exists."""
        path = "output"
        
        # Create directory first
        os.makedirs(path)
        
        # Should not raise an error
        OutputManager.ensure_directory(path)
        
        assert os.path.exists(path)
        assert os.path.isdir(path)
    
    def test_output_path_format_components(self):
        """Test that output path has correct components."""
        topic = "mytopic"
        title = "MYTITLE"
        
        output_path = OutputManager.create_output_path(topic, title)
        
        # Split path and verify components
        parts = output_path.split(os.sep)
        assert len(parts) == 3
        assert parts[0] == "output"
        assert parts[1] == topic
        assert parts[2] == f"{title}_kdp.pdf"
    
    def test_output_path_ends_with_kdp_pdf(self):
        """Test that output path always ends with _kdp.pdf."""
        topic = "test"
        title = "TEST"
        
        output_path = OutputManager.create_output_path(topic, title)
        
        assert output_path.endswith("_kdp.pdf")
    
    def test_create_output_path_with_special_characters(self):
        """Test output path generation with special characters."""
        topic = "test-topic_123"
        title = "TITLE-WITH_CHARS"
        
        output_path = OutputManager.create_output_path(topic, title)
        
        expected = os.path.join("output", "test-topic_123", "TITLE-WITH_CHARS_kdp.pdf")
        assert output_path == expected
    
    def test_multiple_topics_in_same_output(self):
        """Test creating paths for multiple topics in the same output directory."""
        topic1 = "animals"
        title1 = "ANIMALS"
        topic2 = "colors"
        title2 = "COLORS"
        
        path1 = OutputManager.create_output_path(topic1, title1)
        path2 = OutputManager.create_output_path(topic2, title2)
        
        # Both directories should exist
        assert os.path.exists(os.path.join("output", topic1))
        assert os.path.exists(os.path.join("output", topic2))
        
        # Paths should be different
        assert path1 != path2
        assert topic1 in path1
        assert topic2 in path2
