"""Unit tests for WordLoader class."""

import pytest
from pathlib import Path
from kdp_generator.word_loader import WordLoader


class TestWordLoader:
    """Test suite for WordLoader class."""
    
    # Test single word file
    def test_load_single_word_file(self, tmp_path):
        """Test loading a file with a single word."""
        word_file = tmp_path / 'single.txt'
        word_file.write_text('HELLO\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 1
        assert result[0] == 'HELLO'
    
    # Test multiple words file
    def test_load_multiple_words_file(self, tmp_path):
        """Test loading a file with multiple words."""
        word_file = tmp_path / 'multiple.txt'
        word_file.write_text('CAT\nDOG\nBIRD\nFISH\nMOUSE\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 5
        assert result == ['CAT', 'DOG', 'BIRD', 'FISH', 'MOUSE']
    
    # Test empty file
    def test_load_empty_file(self, tmp_path):
        """Test loading an empty file."""
        word_file = tmp_path / 'empty.txt'
        word_file.write_text('')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 0
        assert result == []
    
    def test_load_file_with_only_whitespace(self, tmp_path):
        """Test loading a file with only whitespace lines."""
        word_file = tmp_path / 'whitespace.txt'
        word_file.write_text('   \n\t\n  \n\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 0
        assert result == []
    
    def test_load_file_with_empty_lines(self, tmp_path):
        """Test loading a file with empty lines between words."""
        word_file = tmp_path / 'empty_lines.txt'
        word_file.write_text('CAT\n\nDOG\n\n\nBIRD\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
    
    # Test words with whitespace
    def test_load_words_with_leading_whitespace(self, tmp_path):
        """Test loading words with leading whitespace."""
        word_file = tmp_path / 'leading.txt'
        word_file.write_text('  CAT\n\tDOG\n   BIRD\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify no leading whitespace
        for word in result:
            assert word == word.strip()
    
    def test_load_words_with_trailing_whitespace(self, tmp_path):
        """Test loading words with trailing whitespace."""
        word_file = tmp_path / 'trailing.txt'
        word_file.write_text('CAT  \nDOG\t\nBIRD   \n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify no trailing whitespace
        for word in result:
            assert word == word.strip()
    
    def test_load_words_with_both_leading_and_trailing_whitespace(self, tmp_path):
        """Test loading words with both leading and trailing whitespace."""
        word_file = tmp_path / 'both.txt'
        word_file.write_text('  CAT  \n\tDOG\t\n   BIRD   \n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify no whitespace
        for word in result:
            assert word == word.strip()
    
    # Test words with mixed case
    def test_load_words_with_lowercase(self, tmp_path):
        """Test loading words in lowercase (should be converted to uppercase)."""
        word_file = tmp_path / 'lowercase.txt'
        word_file.write_text('cat\ndog\nbird\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify all uppercase
        for word in result:
            assert word.isupper()
    
    def test_load_words_with_mixed_case(self, tmp_path):
        """Test loading words with mixed case (should be converted to uppercase)."""
        word_file = tmp_path / 'mixed.txt'
        word_file.write_text('CaT\nDoG\nBiRd\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify all uppercase
        for word in result:
            assert word.isupper()
    
    def test_load_words_with_uppercase(self, tmp_path):
        """Test loading words already in uppercase."""
        word_file = tmp_path / 'uppercase.txt'
        word_file.write_text('CAT\nDOG\nBIRD\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify all uppercase
        for word in result:
            assert word.isupper()
    
    def test_load_words_with_mixed_case_and_whitespace(self, tmp_path):
        """Test loading words with both mixed case and whitespace."""
        word_file = tmp_path / 'mixed_whitespace.txt'
        word_file.write_text('  CaT  \n\tDoG\t\n   BiRd   \n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify all uppercase and no whitespace
        for word in result:
            assert word.isupper()
            assert word == word.strip()
    
    # Test file not found
    def test_load_words_file_not_found(self):
        """Test loading a non-existent file."""
        with pytest.raises(FileNotFoundError) as exc_info:
            WordLoader.load_words('nonexistent.txt')
        
        assert "Word source file 'nonexistent.txt' not found" in str(exc_info.value)
    
    # Test filter_words_by_size
    def test_filter_words_by_size_all_fit(self):
        """Test filtering when all words fit within grid size."""
        words = ['CAT', 'DOG', 'BIRD', 'FISH']
        grid_size = 10
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert len(result) == 4
        assert result == words
    
    def test_filter_words_by_size_some_exceed(self):
        """Test filtering when some words exceed grid size."""
        words = ['CAT', 'DOG', 'ELEPHANT', 'BIRD', 'HIPPOPOTAMUS']
        grid_size = 5
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
        # Verify all filtered words fit
        for word in result:
            assert len(word) <= grid_size
    
    def test_filter_words_by_size_all_exceed(self):
        """Test filtering when all words exceed grid size."""
        words = ['ELEPHANT', 'HIPPOPOTAMUS', 'RHINOCEROS']
        grid_size = 5
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert len(result) == 0
        assert result == []
    
    def test_filter_words_by_size_exact_match(self):
        """Test filtering when words exactly match grid size."""
        words = ['CAT', 'DOGS', 'BIRDS', 'FI']
        grid_size = 5
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert len(result) == 4
        assert 'DOGS' in result
        assert 'BIRDS' in result
        assert 'CAT' in result
        assert 'FI' in result
        # Verify words with length <= grid_size are included
        for word in result:
            assert len(word) <= grid_size
    
    def test_filter_words_by_size_empty_list(self):
        """Test filtering an empty word list."""
        words = []
        grid_size = 10
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert len(result) == 0
        assert result == []
    
    def test_filter_words_by_size_single_character_words(self):
        """Test filtering single character words."""
        words = ['A', 'I', 'CAT', 'DOG']
        grid_size = 2
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert len(result) == 2
        assert result == ['A', 'I']
    
    # Test validate_word_count
    def test_validate_word_count_sufficient_words(self):
        """Test validation passes when sufficient words are available."""
        words = ['CAT', 'DOG', 'BIRD', 'FISH', 'MOUSE']
        required = 3
        
        result = WordLoader.validate_word_count(words, required)
        
        assert result is True
    
    def test_validate_word_count_exact_match(self):
        """Test validation passes when word count exactly matches required."""
        words = ['CAT', 'DOG', 'BIRD']
        required = 3
        
        result = WordLoader.validate_word_count(words, required)
        
        assert result is True
    
    def test_validate_word_count_insufficient_words(self):
        """Test validation fails when insufficient words are available."""
        words = ['CAT', 'DOG']
        required = 5
        
        with pytest.raises(ValueError) as exc_info:
            WordLoader.validate_word_count(words, required)
        
        error_msg = str(exc_info.value)
        assert "Word source contains 2 words but 5 are needed per puzzle" in error_msg
    
    def test_validate_word_count_empty_list(self):
        """Test validation fails when word list is empty."""
        words = []
        required = 1
        
        with pytest.raises(ValueError) as exc_info:
            WordLoader.validate_word_count(words, required)
        
        error_msg = str(exc_info.value)
        assert "Word source contains 0 words but 1 are needed per puzzle" in error_msg
    
    def test_validate_word_count_zero_required(self):
        """Test validation passes when zero words are required."""
        words = ['CAT', 'DOG']
        required = 0
        
        result = WordLoader.validate_word_count(words, required)
        
        assert result is True
    
    # Integration tests combining multiple operations
    def test_load_filter_and_validate_workflow(self, tmp_path):
        """Test complete workflow: load, filter, and validate."""
        word_file = tmp_path / 'workflow.txt'
        word_file.write_text('  cat  \n  DOG  \nElephant\nBIRD\nHIPPOPOTAMUS\n')
        
        # Load words
        words = WordLoader.load_words(str(word_file))
        assert len(words) == 5
        assert all(word.isupper() for word in words)
        assert all(word == word.strip() for word in words)
        
        # Filter by grid size
        grid_size = 8
        filtered = WordLoader.filter_words_by_size(words, grid_size)
        assert len(filtered) == 4
        assert 'ELEPHANT' in filtered
        assert 'HIPPOPOTAMUS' not in filtered
        
        # Validate word count
        result = WordLoader.validate_word_count(filtered, 3)
        assert result is True
    
    def test_load_words_with_utf8_encoding(self, tmp_path):
        """Test loading words with UTF-8 encoding."""
        word_file = tmp_path / 'utf8.txt'
        word_file.write_text('CAT\nDOG\nBIRD\n', encoding='utf-8')
        
        result = WordLoader.load_words(str(word_file))
        
        assert len(result) == 3
        assert result == ['CAT', 'DOG', 'BIRD']
    
    def test_load_words_preserves_order(self, tmp_path):
        """Test that word order is preserved from file."""
        word_file = tmp_path / 'order.txt'
        word_file.write_text('ZEBRA\nAPPLE\nMONKEY\nBANANA\n')
        
        result = WordLoader.load_words(str(word_file))
        
        assert result == ['ZEBRA', 'APPLE', 'MONKEY', 'BANANA']
    
    def test_filter_words_preserves_order(self):
        """Test that filtering preserves word order."""
        words = ['ZEBRA', 'APPLE', 'ELEPHANT', 'MONKEY', 'HIPPOPOTAMUS', 'BANANA']
        grid_size = 7
        
        result = WordLoader.filter_words_by_size(words, grid_size)
        
        assert result == ['ZEBRA', 'APPLE', 'MONKEY', 'BANANA']
