"""Property-based tests for word loader functionality.

This module contains property-based tests using Hypothesis to verify
word loading and filtering properties across a wide range of inputs.
"""

import tempfile
import os
from hypothesis import given, settings, strategies as st
from kdp_generator.word_loader import WordLoader


# Feature: kdp-puzzle-generator, Property 9: Word Filtering
# Validates: Requirements 4.2
@given(
    words=st.lists(
        st.text(
            alphabet=st.characters(min_codepoint=65, max_codepoint=90),  # A-Z
            min_size=1,
            max_size=30
        ),
        min_size=1,
        max_size=100
    ),
    grid_size=st.integers(min_value=5, max_value=25)
)
@settings(max_examples=100)
def test_property_9_word_filtering(words, grid_size):
    """
    Property 9: Word Filtering
    
    For any word list and grid size, all words in the filtered result SHALL
    have length less than or equal to the grid size.
    
    **Validates: Requirements 4.2**
    """
    # Filter words by grid size
    filtered_words = WordLoader.filter_words_by_size(words, grid_size)
    
    # Verify all filtered words fit within grid size
    for word in filtered_words:
        assert len(word) <= grid_size, (
            f"Filtered word '{word}' has length {len(word)} which exceeds "
            f"grid size {grid_size}"
        )
    
    # Verify no valid words were excluded
    for word in words:
        if len(word) <= grid_size:
            assert word in filtered_words, (
                f"Word '{word}' with length {len(word)} should be included "
                f"for grid size {grid_size}"
            )
    
    # Verify no invalid words were included
    for word in filtered_words:
        assert word in words, (
            f"Filtered word '{word}' was not in original word list"
        )


# Feature: kdp-puzzle-generator, Property 24: Word Normalization
# Validates: Requirements 8.3, 8.4
@given(
    words=st.lists(
        st.text(
            alphabet='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ',  # ASCII letters only
            min_size=1,
            max_size=20
        ).flatmap(lambda word: st.tuples(
            st.just(word),
            st.sampled_from(['', ' ', '  ', '\t', '\n', ' \t', '\t ', ' \n', '\n ']),  # Leading whitespace
            st.sampled_from(['', ' ', '  ', '\t', '\n', ' \t', '\t ', ' \n', '\n '])   # Trailing whitespace
        ).map(lambda parts: parts[1] + parts[0] + parts[2])),
        min_size=1,
        max_size=50
    )
)
@settings(max_examples=100)
def test_property_24_word_normalization(words):
    """
    Property 24: Word Normalization
    
    For any word source file, all loaded words SHALL be uppercase and SHALL
    have no leading or trailing whitespace.
    
    **Validates: Requirements 8.3, 8.4**
    """
    # Create a temporary file with the words
    with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
        temp_file = f.name
        for word in words:
            f.write(word + '\n')
    
    try:
        # Load words from the file
        loaded_words = WordLoader.load_words(temp_file)
        
        # Verify all words are uppercase (Requirement 8.3)
        for word in loaded_words:
            assert word == word.upper(), (
                f"Word '{word}' is not uppercase"
            )
            assert word.isupper(), (
                f"Word '{word}' contains lowercase letters"
            )
        
        # Verify all words have no leading or trailing whitespace (Requirement 8.4)
        for word in loaded_words:
            assert word == word.strip(), (
                f"Word '{word}' has leading or trailing whitespace"
            )
            assert not word.startswith((' ', '\t', '\n')), (
                f"Word '{word}' has leading whitespace"
            )
            assert not word.endswith((' ', '\t', '\n')), (
                f"Word '{word}' has trailing whitespace"
            )
        
        # Verify that the normalization process preserves the core word content
        # (i.e., the stripped and uppercased version of each input word should be in the output)
        for original_word in words:
            normalized = original_word.strip().upper()
            if normalized:  # Only check non-empty words
                assert normalized in loaded_words, (
                    f"Normalized word '{normalized}' from original '{original_word}' "
                    f"not found in loaded words"
                )
    
    finally:
        # Clean up temporary file
        os.unlink(temp_file)


# Feature: kdp-puzzle-generator, Property 25: Word Source Error Handling
# Validates: Requirements 8.5, 8.6
def test_property_25_missing_file_error_handling():
    """
    Property 25: Word Source Error Handling (Missing File)
    
    For any word source file that is missing, the system SHALL raise
    FileNotFoundError with an appropriate error message.
    
    **Validates: Requirements 8.6**
    """
    # Use a path that definitely doesn't exist
    non_existent_path = "/tmp/nonexistent_word_file_12345.txt"
    
    try:
        WordLoader.load_words(non_existent_path)
        # If we reach here, the validation failed to catch the missing file
        assert False, "WordLoader should have raised FileNotFoundError for missing file"
    except FileNotFoundError as e:
        # Expected behavior: FileNotFoundError is raised with an error message
        assert str(e), "Error message should not be empty"
        assert "not found" in str(e).lower(), "Error message should mention file not found"


# Feature: kdp-puzzle-generator, Property 25: Word Source Error Handling
# Validates: Requirements 8.5, 8.6
@given(
    words=st.lists(
        st.text(
            alphabet=st.characters(min_codepoint=65, max_codepoint=90),  # A-Z
            min_size=1,
            max_size=20
        ),
        min_size=0,
        max_size=50
    ),
    words_per_puzzle=st.integers(min_value=1, max_value=100)
)
@settings(max_examples=100)
def test_property_25_insufficient_words_error_handling(words, words_per_puzzle):
    """
    Property 25: Word Source Error Handling (Insufficient Words)
    
    For any word source file that contains fewer words than words_per_puzzle,
    the system SHALL raise ValueError with an appropriate error message.
    
    **Validates: Requirements 8.5**
    """
    # Only test cases where we have insufficient words
    if len(words) >= words_per_puzzle:
        return  # Skip this test case - we have enough words
    
    # Create a temporary file with insufficient words
    with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
        temp_file = f.name
        for word in words:
            f.write(word + '\n')
    
    try:
        # Load words from the file
        loaded_words = WordLoader.load_words(temp_file)
        
        # Attempt to validate word count - this should raise ValueError
        try:
            WordLoader.validate_word_count(loaded_words, words_per_puzzle)
            # If we reach here, the validation failed to catch insufficient words
            assert False, (
                f"WordLoader should have raised ValueError for insufficient words: "
                f"got {len(loaded_words)} words but need {words_per_puzzle}"
            )
        except ValueError as e:
            # Expected behavior: ValueError is raised with an error message
            assert str(e), "Error message should not be empty"
            assert "word" in str(e).lower(), "Error message should mention words"
            assert str(len(loaded_words)) in str(e), "Error message should include actual word count"
            assert str(words_per_puzzle) in str(e), "Error message should include required word count"
    
    finally:
        # Clean up temporary file
        os.unlink(temp_file)


# Feature: kdp-puzzle-generator, Property 25: Word Source Error Handling
# Validates: Requirements 8.5, 8.6
def test_property_25_empty_file_error_handling():
    """
    Property 25: Word Source Error Handling (Empty File)
    
    For any word source file that is empty or contains only whitespace,
    the system SHALL raise ValueError when validating word count.
    
    **Validates: Requirements 8.5**
    """
    # Create a temporary empty file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
        temp_file = f.name
        f.write('\n\n  \n\t\n')  # Only whitespace
    
    try:
        # Load words from the empty file
        loaded_words = WordLoader.load_words(temp_file)
        
        # Verify that empty file results in empty word list
        assert len(loaded_words) == 0, "Empty file should result in empty word list"
        
        # Attempt to validate word count with any positive requirement
        try:
            WordLoader.validate_word_count(loaded_words, 1)
            # If we reach here, the validation failed to catch insufficient words
            assert False, "WordLoader should have raised ValueError for empty word list"
        except ValueError as e:
            # Expected behavior: ValueError is raised with an error message
            assert str(e), "Error message should not be empty"
            assert "word" in str(e).lower(), "Error message should mention words"
    
    finally:
        # Clean up temporary file
        os.unlink(temp_file)


# Feature: kdp-puzzle-generator, Property 25: Word Source Error Handling
# Validates: Requirements 8.5, 8.6
def test_property_25_unreadable_file_error_handling():
    """
    Property 25: Word Source Error Handling (Unreadable File)
    
    For any word source file that is unreadable (e.g., permission denied),
    the system SHALL raise an appropriate exception.
    
    **Validates: Requirements 8.6**
    """
    # Create a temporary file and make it unreadable
    with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
        temp_file = f.name
        f.write('TEST\n')
    
    try:
        # Make the file unreadable (remove read permissions)
        os.chmod(temp_file, 0o000)
        
        # Attempt to load words from the unreadable file
        try:
            WordLoader.load_words(temp_file)
            # If we reach here, the validation failed to catch the unreadable file
            assert False, "WordLoader should have raised an exception for unreadable file"
        except (PermissionError, OSError) as e:
            # Expected behavior: PermissionError or OSError is raised
            assert str(e), "Error message should not be empty"
    
    finally:
        # Restore permissions and clean up
        try:
            os.chmod(temp_file, 0o644)
            os.unlink(temp_file)
        except:
            pass  # Ignore cleanup errors
