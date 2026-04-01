"""
Puzzle generation module for KDP Puzzle Generator.

This module provides the PuzzleGenerator class which creates word search puzzles
with solution tracking. It supports placing words in 8 directions and filling
empty cells with random letters.
"""

import random
import string
from typing import List, Tuple


class PuzzleGenerator:
    """Generates word search puzzles with solution tracking."""
    
    @staticmethod
    def create_grid(size: int) -> List[List[str]]:
        """
        Create an empty grid of specified size.
        
        Args:
            size: The dimensions of the square grid (size x size)
            
        Returns:
            A 2D list of empty strings representing the grid
        """
        return [["" for _ in range(size)] for _ in range(size)]
    
    @staticmethod
    def place_word(grid: List[List[str]], word: str, max_overlap: int = 1) -> List[Tuple[int, int]]:
        """
        Attempt to place a word in the grid in one of 8 directions.
        
        Supports all 8 directions:
        - right (1, 0)
        - left (-1, 0)
        - down (0, 1)
        - up (0, -1)
        - diagonal-down-right (1, 1)
        - diagonal-down-left (-1, 1)
        - diagonal-up-right (1, -1)
        - diagonal-up-left (-1, -1)
        
        Args:
            grid: The current grid state (2D list of strings)
            word: The word to place in the grid
            max_overlap: Maximum allowed letter overlap with existing words
            
        Returns:
            List of (row, col) positions if successful, empty list otherwise
        """
        size = len(grid)
        
        # All 8 directions: (delta_col, delta_row)
        directions = [
            (1, 0),   # right
            (-1, 0),  # left
            (0, 1),   # down
            (0, -1),  # up
            (1, 1),   # diagonal-down-right
            (1, -1),  # diagonal-up-right
            (-1, 1),  # diagonal-down-left
            (-1, -1)  # diagonal-up-left
        ]
        
        # Try up to 200 random placements
        for _ in range(200):
            # Pick random direction and starting position
            dc, dr = random.choice(directions)
            r = random.randint(0, size - 1)
            c = random.randint(0, size - 1)
            
            positions = []
            overlap = 0
            ok = True
            
            # Check if word fits in this position and direction
            for i, letter in enumerate(word):
                rr = r + dr * i
                cc = c + dc * i
                
                # Check bounds
                if rr < 0 or rr >= size or cc < 0 or cc >= size:
                    ok = False
                    break
                
                current = grid[rr][cc]
                
                if current == "":
                    # Empty cell - can place letter here
                    positions.append((rr, cc))
                elif current == letter:
                    # Letter already matches - count as overlap
                    overlap += 1
                    if overlap > max_overlap:
                        ok = False
                        break
                    positions.append((rr, cc))
                else:
                    # Different letter - can't place here
                    ok = False
                    break
            
            # If placement is valid, place the word
            if ok:
                for i, (rr, cc) in enumerate(positions):
                    grid[rr][cc] = word[i]
                return positions
        
        # Failed to place word after all attempts
        return []
    
    @staticmethod
    def fill_grid(grid: List[List[str]]) -> None:
        """
        Fill all empty cells in the grid with random uppercase letters.
        
        Args:
            grid: The grid to fill (modified in place)
        """
        for r in range(len(grid)):
            for c in range(len(grid[r])):
                if grid[r][c] == "":
                    grid[r][c] = random.choice(string.ascii_uppercase)
    
    @staticmethod
    def generate_puzzle(words: List[str], size: int) -> Tuple[List[List[str]], List[List[Tuple[int, int]]]]:
        """
        Generate a complete word search puzzle with solution tracking.
        
        Args:
            words: List of words to place in the puzzle
            size: Grid dimensions (size x size)
            
        Returns:
            Tuple of (grid, solution_positions) where:
            - grid: 2D list of letters
            - solution_positions: List of position lists for each successfully placed word
        """
        grid = PuzzleGenerator.create_grid(size)
        solution_positions = []
        
        # Sort words by length (longest first) for better placement success
        sorted_words = sorted(words, key=len, reverse=True)
        
        # Try to place each word
        for word in sorted_words:
            positions = PuzzleGenerator.place_word(grid, word)
            if positions:
                solution_positions.append(positions)
        
        # Fill remaining empty cells with random letters
        PuzzleGenerator.fill_grid(grid)
        
        return grid, solution_positions
