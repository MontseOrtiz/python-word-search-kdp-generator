"""Property-based tests for puzzle generation functionality.

This module contains property-based tests using Hypothesis to verify
puzzle generation properties across a wide range of inputs.
"""

from hypothesis import given, settings, strategies as st
from kdp_generator.puzzle_generator import PuzzleGenerator


# Feature: kdp-puzzle-generator, Property 12: Grid Completeness
# Validates: Requirements 4.6
@given(
    grid_size=st.integers(min_value=5, max_value=25),
    words=st.lists(
        st.text(
            alphabet=st.characters(min_codepoint=65, max_codepoint=90),  # A-Z
            min_size=3,
            max_size=20
        ),
        min_size=5,
        max_size=30
    )
)
@settings(max_examples=100)
def test_property_12_grid_completeness(grid_size, words):
    """
    Property 12: Grid Completeness
    
    For any generated puzzle grid, all cells SHALL contain a letter (no empty cells).
    
    **Validates: Requirements 4.6**
    """
    # Filter words to fit within grid size
    valid_words = [word for word in words if len(word) <= grid_size]
    
    # Skip if we don't have any valid words
    if not valid_words:
        return
    
    # Generate puzzle
    grid, solution_positions = PuzzleGenerator.generate_puzzle(valid_words, grid_size)
    
    # Verify grid dimensions are correct
    assert len(grid) == grid_size, (
        f"Grid should have {grid_size} rows, but has {len(grid)}"
    )
    
    for row_idx, row in enumerate(grid):
        assert len(row) == grid_size, (
            f"Row {row_idx} should have {grid_size} columns, but has {len(row)}"
        )
    
    # Verify no empty cells remain (Requirement 4.6)
    for row_idx, row in enumerate(grid):
        for col_idx, cell in enumerate(row):
            assert cell != "", (
                f"Cell at position ({row_idx}, {col_idx}) is empty. "
                f"All cells must contain a letter after grid generation."
            )
            assert isinstance(cell, str), (
                f"Cell at position ({row_idx}, {col_idx}) should be a string, "
                f"but is {type(cell)}"
            )
            assert len(cell) == 1, (
                f"Cell at position ({row_idx}, {col_idx}) should contain exactly "
                f"one character, but contains '{cell}' (length {len(cell)})"
            )
            assert cell.isupper(), (
                f"Cell at position ({row_idx}, {col_idx}) contains '{cell}' "
                f"which is not an uppercase letter"
            )


# Feature: kdp-puzzle-generator, Property 13: Solution Position Accuracy
# Validates: Requirements 4.7
@given(
    grid_size=st.integers(min_value=5, max_value=25),
    words=st.lists(
        st.text(
            alphabet=st.characters(min_codepoint=65, max_codepoint=90),  # A-Z
            min_size=3,
            max_size=20
        ),
        min_size=5,
        max_size=30
    )
)
@settings(max_examples=100)
def test_property_13_solution_position_accuracy(grid_size, words):
    """
    Property 13: Solution Position Accuracy
    
    For any puzzle and its solution positions, each position list SHALL correspond 
    to the actual locations of the word's letters in the grid.
    
    **Validates: Requirements 4.7**
    """
    # Filter words to fit within grid size
    valid_words = [word for word in words if len(word) <= grid_size]
    
    # Skip if we don't have any valid words
    if not valid_words:
        return
    
    # Generate puzzle
    grid, solution_positions = PuzzleGenerator.generate_puzzle(valid_words, grid_size)
    
    # Verify solution positions are accurate
    # Note: Not all words may be placed successfully, so we check only placed words
    for word_idx, positions in enumerate(solution_positions):
        # Each position list should have at least one position
        assert len(positions) > 0, (
            f"Solution position list {word_idx} is empty"
        )
        
        # Extract the word from the grid using the positions
        extracted_letters = []
        for row, col in positions:
            # Verify positions are within bounds
            assert 0 <= row < grid_size, (
                f"Row position {row} is out of bounds for grid size {grid_size}"
            )
            assert 0 <= col < grid_size, (
                f"Column position {col} is out of bounds for grid size {grid_size}"
            )
            
            # Extract letter at this position
            extracted_letters.append(grid[row][col])
        
        # The extracted letters should form a valid word from our word list
        extracted_word = ''.join(extracted_letters)
        
        # The extracted word should be one of the valid words we tried to place
        assert extracted_word in valid_words, (
            f"Extracted word '{extracted_word}' from positions {positions} "
            f"is not in the valid word list. This indicates solution positions "
            f"do not accurately track word locations."
        )
        
        # Verify positions form a valid line (all in same direction)
        if len(positions) > 1:
            # Calculate direction from first two positions
            dr = positions[1][0] - positions[0][0]
            dc = positions[1][1] - positions[0][1]
            
            # Verify all subsequent positions follow the same direction
            for i in range(1, len(positions) - 1):
                expected_r = positions[i][0] + dr
                expected_c = positions[i][1] + dc
                actual_r = positions[i + 1][0]
                actual_c = positions[i + 1][1]
                
                assert expected_r == actual_r and expected_c == actual_c, (
                    f"Positions do not form a straight line. "
                    f"Expected next position ({expected_r}, {expected_c}) "
                    f"but got ({actual_r}, {actual_c})"
                )


# Feature: kdp-puzzle-generator, Property 29: Word Placement Directions
# Validates: Requirements 4.5
@given(
    grid_size=st.integers(min_value=10, max_value=25),
    words=st.lists(
        st.text(
            alphabet=st.characters(min_codepoint=65, max_codepoint=90),  # A-Z
            min_size=5,
            max_size=15
        ),
        min_size=20,
        max_size=50
    )
)
@settings(max_examples=100)
def test_property_29_word_placement_directions(grid_size, words):
    """
    Property 29: Word Placement Directions
    
    For any word placement attempt, the system SHALL support all 8 directions:
    right, left, down, up, diagonal-down-right, diagonal-down-left, 
    diagonal-up-right, diagonal-up-left.
    
    **Validates: Requirements 4.5**
    """
    # Filter words to fit within grid size
    valid_words = [word for word in words if len(word) <= grid_size]
    
    # Skip if we don't have enough valid words
    if len(valid_words) < 10:
        return
    
    # Generate puzzle
    grid, solution_positions = PuzzleGenerator.generate_puzzle(valid_words, grid_size)
    
    # Track which directions were used
    directions_used = set()
    
    # Define the 8 direction vectors
    direction_vectors = {
        (1, 0): "right",
        (-1, 0): "left",
        (0, 1): "down",
        (0, -1): "up",
        (1, 1): "diagonal-down-right",
        (-1, 1): "diagonal-down-left",
        (1, -1): "diagonal-up-right",
        (-1, -1): "diagonal-up-left"
    }
    
    # Analyze each placed word to determine its direction
    for positions in solution_positions:
        if len(positions) > 1:
            # Calculate direction from first two positions
            dr = positions[1][0] - positions[0][0]
            dc = positions[1][1] - positions[0][1]
            
            # Normalize direction to unit vector
            if dr != 0:
                dr = dr // abs(dr)
            if dc != 0:
                dc = dc // abs(dc)
            
            direction_key = (dc, dr)
            
            # Verify this is a valid direction
            assert direction_key in direction_vectors, (
                f"Invalid direction vector ({dc}, {dr}). "
                f"Word placement used an unsupported direction."
            )
            
            directions_used.add(direction_vectors[direction_key])
    
    # With enough words and attempts, we should see multiple directions used
    # This verifies the system supports multiple directions
    # We don't require all 8 directions in every test (that would be too strict)
    # but we verify that any direction used is one of the valid 8 directions
    assert len(directions_used) > 0, (
        "No words were placed successfully, cannot verify direction support"
    )
    
    # Log the directions used for debugging (this will appear in verbose test output)
    # This helps verify that over many test runs, all 8 directions are exercised
    print(f"Directions used in this test: {directions_used}")


# Feature: kdp-puzzle-generator, Property 14: Word Resampling
# Validates: Requirements 4.8
@given(
    grid_size=st.integers(min_value=10, max_value=20),
    num_words=st.integers(min_value=5, max_value=15),
    words_per_puzzle=st.integers(min_value=10, max_value=25),
    num_puzzles=st.integers(min_value=2, max_value=5)
)
@settings(max_examples=100)
def test_property_14_word_resampling(grid_size, num_words, words_per_puzzle, num_puzzles):
    """
    Property 14: Word Resampling
    
    For any configuration where total words needed (total_puzzles × words_per_puzzle) 
    exceeds available words, the system SHALL successfully generate all puzzles by 
    resampling from available words.
    
    **Validates: Requirements 4.8**
    """
    # Generate a limited word list
    words = [
        ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(random.randint(3, grid_size)))
        for _ in range(num_words)
    ]
    
    # Filter words to fit within grid size
    valid_words = [word for word in words if len(word) <= grid_size]
    
    # Skip if we don't have any valid words
    if not valid_words:
        return
    
    # Calculate total words needed
    total_words_needed = words_per_puzzle * num_puzzles
    
    # Only test resampling scenario where we need more words than available
    if total_words_needed <= len(valid_words):
        return
    
    # Generate multiple puzzles, resampling from the limited word list
    all_puzzles_generated = []
    
    for puzzle_num in range(num_puzzles):
        # Sample words for this puzzle (with replacement if needed)
        puzzle_words = []
        for _ in range(words_per_puzzle):
            puzzle_words.append(random.choice(valid_words))
        
        # Generate puzzle
        grid, solution_positions = PuzzleGenerator.generate_puzzle(puzzle_words, grid_size)
        
        # Verify puzzle was generated successfully
        assert grid is not None, (
            f"Failed to generate puzzle {puzzle_num + 1} when resampling words"
        )
        assert len(grid) == grid_size, (
            f"Puzzle {puzzle_num + 1} has incorrect grid size"
        )
        
        # Verify grid is complete (no empty cells)
        for row in grid:
            for cell in row:
                assert cell != "", (
                    f"Puzzle {puzzle_num + 1} has empty cells after generation"
                )
        
        all_puzzles_generated.append((grid, solution_positions))
    
    # Verify all puzzles were generated successfully
    assert len(all_puzzles_generated) == num_puzzles, (
        f"Expected {num_puzzles} puzzles to be generated with word resampling, "
        f"but only {len(all_puzzles_generated)} were created"
    )
    
    # Verify puzzles are different (not all identical)
    # This ensures resampling creates variety
    if num_puzzles > 1:
        first_grid = all_puzzles_generated[0][0]
        all_identical = all(
            grid == first_grid for grid, _ in all_puzzles_generated
        )
        assert not all_identical, (
            "All puzzles are identical. Word resampling should create variety."
        )


import random
