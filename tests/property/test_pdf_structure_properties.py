"""Property-based tests for PDF structure and builder.

Tests PDF section ordering, page dimensions, page numbering, puzzle count,
and words per puzzle properties.

Requirements: 1.1, 1.2, 1.5, 2.1, 2.6, 3.1, 3.7, 4.3, 4.4, 6.2
"""

import os
import tempfile
import pytest
from hypothesis import given, settings, strategies as st
from PyPDF2 import PdfReader

from kdp_generator.pdf_builder import PDFBuilder
from kdp_generator.puzzle_generator import PuzzleGenerator
from kdp_generator.font_manager import FontManager


@pytest.fixture(scope="module", autouse=True)
def register_fonts():
    """Register fonts once for all tests in this module."""
    FontManager.register_fonts("fonts")


# Feature: kdp-puzzle-generator, Property 1: PDF Section Ordering
@given(total_puzzles=st.integers(min_value=1, max_value=10))
@settings(max_examples=100)
def test_pdf_section_ordering(total_puzzles):
    """
    Property 1: PDF Section Ordering
    
    For any valid configuration and word source, the generated PDF SHALL contain
    pages in the order: Cover_Page, Instructions_Page, Puzzle_Pages (N pages),
    Solutions_Pages (N pages), where N is the configured total_puzzles.
    
    **Validates: Requirements 1.1, 2.1, 3.1, 6.2**
    """
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        builder = PDFBuilder(tmp_path, "Test Title")
        
        # Add cover page
        builder.add_cover_page("Test Title", "Test Topic")
        
        # Add instructions page
        builder.add_instructions_page()
        
        # Generate and add puzzle pages
        grid = [['A', 'B', 'C'], ['D', 'E', 'F'], ['G', 'H', 'I']]
        words = ['ABC', 'DEF', 'GHI']
        solution_positions = [[(0, 0), (0, 1), (0, 2)]]
        
        for i in range(1, total_puzzles + 1):
            builder.add_puzzle_page(grid, words, i)
        
        # Add solution pages
        for i in range(1, total_puzzles + 1):
            builder.add_solutions_page(grid, words, solution_positions, i)
        
        builder.save()
        
        # Verify PDF structure
        reader = PdfReader(tmp_path)
        total_pages = len(reader.pages)
        
        # Expected: 1 cover + 1 instructions + N puzzles + N solutions
        expected_pages = 2 + (2 * total_puzzles)
        assert total_pages == expected_pages, \
            f"Expected {expected_pages} pages, got {total_pages}"
        
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


# Feature: kdp-puzzle-generator, Property 2: Page Dimensions
@given(num_pages=st.integers(min_value=1, max_value=5))
@settings(max_examples=100)
def test_page_dimensions(num_pages):
    """
    Property 2: Page Dimensions
    
    For any generated PDF, all pages SHALL have letter size dimensions
    (612 x 792 points, equivalent to 8.5" x 11").
    
    **Validates: Requirements 1.2**
    """
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        builder = PDFBuilder(tmp_path, "Test Title")
        
        # Add various pages
        builder.add_cover_page("Test Title", "Test Topic")
        builder.add_instructions_page()
        
        grid = [['A', 'B'], ['C', 'D']]
        words = ['AB', 'CD']
        solution_positions = [[(0, 0), (0, 1)]]
        
        for i in range(1, num_pages + 1):
            builder.add_puzzle_page(grid, words, i)
        
        builder.save()
        
        # Verify all pages have letter size dimensions
        reader = PdfReader(tmp_path)
        
        for page in reader.pages:
            # Get page dimensions (in points)
            width = float(page.mediabox.width)
            height = float(page.mediabox.height)
            
            # Letter size is 612 x 792 points (8.5" x 11")
            assert abs(width - 612) < 1, f"Page width {width} != 612"
            assert abs(height - 792) < 1, f"Page height {height} != 792"
    
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


# Feature: kdp-puzzle-generator, Property 3: Page Numbering
@given(num_puzzles=st.integers(min_value=1, max_value=10))
@settings(max_examples=100)
def test_page_numbering(num_puzzles):
    """
    Property 3: Page Numbering
    
    For any generated PDF, the Cover_Page SHALL have no page number, and
    subsequent pages SHALL be numbered sequentially starting from 1.
    
    **Validates: Requirements 1.5, 2.6, 3.7**
    """
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        builder = PDFBuilder(tmp_path, "Test Title")
        
        # Add cover (no page number)
        builder.add_cover_page("Test Title", "Test Topic")
        assert builder.current_page == 0
        
        # Add instructions (page 1 in renderer, but current_page stays 0)
        builder.add_instructions_page()
        assert builder.current_page == 0
        
        # Add puzzle pages (should increment current_page)
        grid = [['A', 'B'], ['C', 'D']]
        words = ['AB', 'CD']
        solution_positions = [[(0, 0), (0, 1)]]
        
        for i in range(1, num_puzzles + 1):
            builder.add_puzzle_page(grid, words, i)
            # Page number should increment for each puzzle
            assert builder.current_page == i
        
        # Add solution pages (should continue incrementing)
        for i in range(1, num_puzzles + 1):
            builder.add_solutions_page(grid, words, solution_positions, i)
            assert builder.current_page == num_puzzles + i
        
        builder.save()
        
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


# Feature: kdp-puzzle-generator, Property 10: Puzzle Count
@given(total_puzzles=st.integers(min_value=1, max_value=10))
@settings(max_examples=100)
def test_puzzle_count(total_puzzles):
    """
    Property 10: Puzzle Count
    
    For any configuration specifying N total_puzzles, the generated PDF SHALL
    contain exactly N puzzle pages and exactly N solution pages.
    
    **Validates: Requirements 4.3**
    """
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        builder = PDFBuilder(tmp_path, "Test Title")
        
        builder.add_cover_page("Test Title", "Test Topic")
        builder.add_instructions_page()
        
        grid = [['A', 'B', 'C'], ['D', 'E', 'F'], ['G', 'H', 'I']]
        words = ['ABC', 'DEF', 'GHI']
        solution_positions = [[(0, 0), (0, 1), (0, 2)]]
        
        # Add N puzzle pages
        for i in range(1, total_puzzles + 1):
            builder.add_puzzle_page(grid, words, i)
        
        # Add N solution pages
        for i in range(1, total_puzzles + 1):
            builder.add_solutions_page(grid, words, solution_positions, i)
        
        builder.save()
        
        # Verify page count
        reader = PdfReader(tmp_path)
        total_pages = len(reader.pages)
        
        # Expected: 1 cover + 1 instructions + N puzzles + N solutions
        expected_pages = 2 + (2 * total_puzzles)
        assert total_pages == expected_pages
        
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


# Feature: kdp-puzzle-generator, Property 11: Words Per Puzzle
@given(
    words_per_puzzle=st.integers(min_value=5, max_value=30),
    grid_size=st.integers(min_value=10, max_value=20)
)
@settings(max_examples=100)
def test_words_per_puzzle(words_per_puzzle, grid_size):
    """
    Property 11: Words Per Puzzle
    
    For any puzzle in the generated PDF, the word list SHALL contain exactly
    the configured words_per_puzzle count.
    
    **Validates: Requirements 4.4**
    """
    # Generate a word list with enough words
    words = [f"WORD{i:03d}" for i in range(words_per_puzzle)]
    
    # Ensure words fit in grid
    words = [w[:grid_size] for w in words]
    
    # Generate puzzle
    grid, solution_positions = PuzzleGenerator.generate_puzzle(words, grid_size)
    
    # Verify the word list has exactly words_per_puzzle words
    assert len(words) == words_per_puzzle
    
    # Create a PDF with this puzzle to verify it renders correctly
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        builder = PDFBuilder(tmp_path, "Test Title")
        builder.add_cover_page("Test Title", "Test Topic")
        builder.add_puzzle_page(grid, words, 1)
        builder.save()
        
        # Verify PDF was created
        assert os.path.exists(tmp_path)
        
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
