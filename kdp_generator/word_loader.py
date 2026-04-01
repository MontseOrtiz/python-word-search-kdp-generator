"""Word source loader module for KDP Puzzle Generator.

This module handles loading and processing word lists from text files.
"""


class WordLoader:
    """Loads and processes word lists from text files."""
    
    @staticmethod
    def load_words(file_path: str) -> list[str]:
        """
        Load words from text file (one per line).
        
        Args:
            file_path: Path to word list file
            
        Returns:
            List of normalized words (uppercase, stripped)
            
        Raises:
            FileNotFoundError: If word file doesn't exist
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                words = []
                for line in f:
                    word = line.strip().upper()
                    if word:  # Skip empty lines
                        words.append(word)
                return words
        except FileNotFoundError:
            raise FileNotFoundError(f"Error: Word source file '{file_path}' not found")
    
    @staticmethod
    def filter_words_by_size(words: list[str], max_size: int) -> list[str]:
        """
        Filter words that fit within grid dimensions.
        
        Args:
            words: List of words to filter
            max_size: Maximum word length (grid size)
            
        Returns:
            List of words with length <= max_size
        """
        return [word for word in words if len(word) <= max_size]
    
    @staticmethod
    def validate_word_count(words: list[str], required: int) -> bool:
        """
        Ensure sufficient words are available.
        
        Args:
            words: Available word list
            required: Minimum required words
            
        Returns:
            True if sufficient
            
        Raises:
            ValueError: If insufficient words are available
        """
        if len(words) < required:
            raise ValueError(
                f"Error: Word source contains {len(words)} words but {required} are needed per puzzle"
            )
        return True
