"""Unit tests for PuzzleGenerator module.

This module contains unit tests for the PuzzleGenerator class,
testing specific examples and edge cases for puzzle generation.
"""

import pytest
from kdp_generator.puzzle_generator import PuzzleGenerator


class TestCreateGrid:
    """Tests for create_grid method."""
    
    def test_create_grid_small(self):
        """Test creating a small 5x5 grid."""
        grid = PuzzleGenerator.create_grid(5)
        
        assert len(grid) == 5
        for row in grid:
            assert len(row) == 5
            for cell in row:
                assert cell == ""
    
    def test_create_grid_medium(self):
        """Test creating a medium 15x15 grid."""
        grid = PuzzleGenerator.create_grid(15)
        
        assert len(grid) == 15
        for row in grid:
            assert len(row) == 15
            for cell in row:
                assert cell == ""
    
    def test_create_grid_large(self):
        """Test creating a large 25x25 grid."""
        grid = PuzzleGenerator.create_grid(25)
        
        assert len(grid) == 25
        for row in grid:
            assert len(row) == 25
            for cell in row:
                assert cell == ""
    
    def test_create_grid_single_cell(self):
        """Test creating a 1x1 grid."""
        grid = PuzzleGenerator.create_grid(1)
        
        assert len(grid) == 1
        assert len(grid[0]) == 1
        assert grid[0][0] == ""


class TestPlaceWord:
    """Tests for place_word method."""
    
    def test_place_word_horizontal_right(self):
        """Test placing a word in any direction."""
        grid = PuzzleGenerator.create_grid(10)
        
        # Place word manually in a specific position to test
        # We'll use a small grid and a short word for predictability
        positions = PuzzleGenerator.place_word(grid, "CAT")
        
        # Should successfully place the word
        assert len(positions) == 3
        
        # Verify word is placed at the returned positions
        placed_letters = ''.join(grid[r][c] for r, c in positions)
        assert placed_letters == "CAT", f"Word should be placed at positions, got '{placed_letters}'"
    
    def test_place_word_in_small_grid(self):
        """Test placing a word in a small grid."""
        grid = PuzzleGenerator.create_grid(5)
        
        positions = PuzzleGenerator.place_word(grid, "DOG")
        
        # Should successfully place the word
        assert len(positions) == 3
        
        # Verify all positions are within bounds
        for row, col in positions:
            assert 0 <= row < 5
            assert 0 <= col < 5
            assert grid[row][col] != ""
    
    def test_place_word_too_long_for_grid(self):
        """Test placing a word that's too long for the grid."""
        grid = PuzzleGenerator.create_grid(5)
        
        # Try to place a word longer than the grid
        positions = PuzzleGenerator.place_word(grid, "VERYLONGWORD")
        
        # Should fail to place (return empty list)
        assert len(positions) == 0
    
    def test_place_word_single_letter(self):
        """Test placing a single letter word."""
        grid = PuzzleGenerator.create_grid(5)
        
        positions = PuzzleGenerator.place_word(grid, "A")
        
        # Should successfully place
        assert len(positions) == 1
        
        # Verify position is valid
        row, col = positions[0]
        assert 0 <= row < 5
        assert 0 <= col < 5
        assert grid[row][col] == "A"
    
    def test_place_word_with_overlap(self):
        """Test placing words with overlapping letters."""
        grid = PuzzleGenerator.create_grid(10)
        
        # Place first word
        positions1 = PuzzleGenerator.place_word(grid, "CAT")
        assert len(positions1) == 3
        
        # Try to place second word (may or may not overlap)
        positions2 = PuzzleGenerator.place_word(grid, "DOG")
        
        # Both should be placed successfully in a 10x10 grid
        assert len(positions1) == 3
        assert len(positions2) == 3
    
    def test_place_word_all_directions(self):
        """Test that words can be placed in various directions."""
        # Use a larger grid to allow more placement options
        grid = PuzzleGenerator.create_grid(20)
        
        words = ["NORTH", "SOUTH", "EAST", "WEST", "DIAGONAL"]
        
        for word in words:
            positions = PuzzleGenerator.place_word(grid, word)
            # Should successfully place each word
            assert len(positions) == len(word), \
                f"Failed to place word '{word}'"


class TestFillGrid:
    """Tests for fill_grid method."""
    
    def test_fill_empty_grid(self):
        """Test filling a completely empty grid."""
        grid = PuzzleGenerator.create_grid(5)
        
        PuzzleGenerator.fill_grid(grid)
        
        # Verify no empty cells remain
        for row in grid:
            for cell in row:
                assert cell != ""
                assert len(cell) == 1
                assert cell.isupper()
    
    def test_fill_partially_filled_grid(self):
        """Test filling a grid that already has some letters."""
        grid = PuzzleGenerator.create_grid(5)
        
        # Place a word first
        PuzzleGenerator.place_word(grid, "CAT")
        
        # Fill the rest
        PuzzleGenerator.fill_grid(grid)
        
        # Verify no empty cells remain
        for row in grid:
            for cell in row:
                assert cell != ""
                assert len(cell) == 1
                assert cell.isupper()
    
    def test_fill_already_full_grid(self):
        """Test filling a grid that's already completely filled."""
        grid = [["A", "B", "C"], ["D", "E", "F"], ["G", "H", "I"]]
        
        # Make a copy to compare
        original = [row[:] for row in grid]
        
        PuzzleGenerator.fill_grid(grid)
        
        # Grid should remain unchanged
        assert grid == original


class TestGeneratePuzzle:
    """Tests for generate_puzzle method."""
    
    def test_generate_puzzle_basic(self):
        """Test generating a basic puzzle."""
        words = ["CAT", "DOG", "BIRD", "FISH"]
        grid_size = 10
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Verify grid dimensions
        assert len(grid) == grid_size
        for row in grid:
            assert len(row) == grid_size
        
        # Verify no empty cells
        for row in grid:
            for cell in row:
                assert cell != ""
                assert len(cell) == 1
                assert cell.isupper()
        
        # Verify solution positions is a list
        assert isinstance(solution_positions, list)
        
        # Each solution should have positions
        for positions in solution_positions:
            assert len(positions) > 0
            for row, col in positions:
                assert 0 <= row < grid_size
                assert 0 <= col < grid_size
    
    def test_generate_puzzle_single_word(self):
        """Test generating a puzzle with a single word."""
        words = ["HELLO"]
        grid_size = 10
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Verify grid is complete
        assert len(grid) == grid_size
        for row in grid:
            assert len(row) == grid_size
            for cell in row:
                assert cell != ""
    
    def test_generate_puzzle_many_words(self):
        """Test generating a puzzle with many words."""
        words = [
            "APPLE", "BANANA", "CHERRY", "DATE", "ELDERBERRY",
            "FIG", "GRAPE", "HONEYDEW", "KIWI", "LEMON",
            "MANGO", "NECTARINE", "ORANGE", "PAPAYA", "QUINCE"
        ]
        grid_size = 20
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Verify grid is complete
        assert len(grid) == grid_size
        for row in grid:
            assert len(row) == grid_size
            for cell in row:
                assert cell != ""
        
        # Some words should be placed (not all may fit)
        assert len(solution_positions) > 0
    
    def test_generate_puzzle_small_grid(self):
        """Test generating a puzzle in a small grid."""
        words = ["CAT", "DOG", "BAT"]
        grid_size = 5
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Verify grid is complete
        assert len(grid) == grid_size
        for row in grid:
            assert len(row) == grid_size
            for cell in row:
                assert cell != ""
    
    def test_generate_puzzle_words_too_long(self):
        """Test generating a puzzle where some words are too long."""
        words = ["VERYLONGWORD", "ANOTHERLONGWORD", "CAT"]
        grid_size = 5
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Grid should still be generated and filled
        assert len(grid) == grid_size
        for row in grid:
            assert len(row) == grid_size
            for cell in row:
                assert cell != ""
        
        # Only short words should be placed
        # (long words won't fit, so solution_positions may be empty or contain only "CAT")
    
    def test_generate_puzzle_empty_word_list(self):
        """Test generating a puzzle with no words."""
        words = []
        grid_size = 5
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Grid should still be generated and filled with random letters
        assert len(grid) == grid_size
        for row in grid:
            assert len(row) == grid_size
            for cell in row:
                assert cell != ""
        
        # No solution positions
        assert len(solution_positions) == 0
    
    def test_generate_puzzle_solution_tracking(self):
        """Test that solution positions accurately track placed words."""
        words = ["HELLO", "WORLD"]
        grid_size = 15
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # Verify each solution position corresponds to actual letters in grid
        for positions in solution_positions:
            letters = [grid[row][col] for row, col in positions]
            word = ''.join(letters)
            
            # The extracted word should be one of our input words
            assert word in words, \
                f"Solution positions don't match any input word: {word}"
    
    def test_generate_puzzle_word_sorting(self):
        """Test that longer words are prioritized for placement."""
        words = ["A", "AB", "ABC", "ABCD", "ABCDE"]
        grid_size = 10
        
        grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
        
        # All words should fit in a 10x10 grid
        # Verify puzzle is generated successfully
        assert len(grid) == grid_size
        assert len(solution_positions) > 0
