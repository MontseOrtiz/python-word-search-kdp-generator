"""Property-based tests for OutputManager module.

Tests universal properties that should hold for all valid inputs.
"""

import os
import shutil
from hypothesis import given, settings, strategies as st
from kdp_generator.output_manager import OutputManager


# Feature: kdp-puzzle-generator, Property 4: Output Filename Format
# For any book title and word source topic, the output file path SHALL match 
# the format "output/{topic}/{title}_kdp.pdf".
# Validates: Requirements 1.3, 10.5
@given(
    topic=st.text(
        min_size=1, 
        max_size=50, 
        alphabet=st.characters(
            min_codepoint=32,
            max_codepoint=126,
            blacklist_characters='/\\:*?"<>|'
        )
    ),
    title=st.text(
        min_size=1, 
        max_size=50, 
        alphabet=st.characters(
            min_codepoint=32,
            max_codepoint=126,
            blacklist_characters='/\\:*?"<>|'
        )
    )
)
@settings(max_examples=100)
def test_output_filename_format(topic, title):
    """
    Property 4: Output Filename Format
    
    For any book title and word source topic, the output file path SHALL match 
    the format "output/{topic}/{title}_kdp.pdf".
    
    **Validates: Requirements 1.3, 10.5**
    """
    # Generate the output path
    output_path = OutputManager.create_output_path(topic, title)
    
    # Verify the path matches the expected format
    expected_path = os.path.join("output", topic, f"{title}_kdp.pdf")
    assert output_path == expected_path, \
        f"Expected path '{expected_path}', got '{output_path}'"
    
    # Verify the path components
    path_parts = output_path.split(os.sep)
    assert path_parts[0] == "output", "First component should be 'output'"
    assert path_parts[1] == topic, f"Second component should be topic '{topic}'"
    assert path_parts[2] == f"{title}_kdp.pdf", \
        f"Filename should be '{title}_kdp.pdf'"
    
    # Clean up created directories
    if os.path.exists("output"):
        shutil.rmtree("output")


# Feature: kdp-puzzle-generator, Property 28: Directory Creation
# For any output path where the directory does not exist, the system SHALL 
# create all necessary directories including the topic-specific subdirectory.
# Validates: Requirements 10.1, 10.2, 10.3
@given(
    topic=st.text(
        min_size=1, 
        max_size=50, 
        alphabet=st.characters(
            min_codepoint=32,
            max_codepoint=126,
            blacklist_characters='/\\:*?"<>|'
        )
    ),
    title=st.text(
        min_size=1, 
        max_size=50, 
        alphabet=st.characters(
            min_codepoint=32,
            max_codepoint=126,
            blacklist_characters='/\\:*?"<>|'
        )
    )
)
@settings(max_examples=100)
def test_directory_creation(topic, title):
    """
    Property 28: Directory Creation
    
    For any output path where the directory does not exist, the system SHALL 
    create all necessary directories including the topic-specific subdirectory.
    
    **Validates: Requirements 10.1, 10.2, 10.3**
    """
    # Clean up any existing output directory first
    if os.path.exists("output"):
        shutil.rmtree("output")
    
    # Verify the directory doesn't exist
    output_dir = os.path.join("output", topic)
    assert not os.path.exists(output_dir), \
        "Output directory should not exist before creation"
    
    # Create the output path (which should create directories)
    output_path = OutputManager.create_output_path(topic, title)
    
    # Verify the output directory was created
    assert os.path.exists("output"), "Output directory should be created"
    assert os.path.isdir("output"), "Output should be a directory"
    
    # Verify the topic subdirectory was created
    assert os.path.exists(output_dir), \
        f"Topic subdirectory '{output_dir}' should be created"
    assert os.path.isdir(output_dir), \
        f"Topic subdirectory '{output_dir}' should be a directory"
    
    # Clean up
    if os.path.exists("output"):
        shutil.rmtree("output")
