"""Unit tests for PDFBuilder class.

Tests PDF initialization, page creation order, page numbering logic,
canvas operations, and save functionality.

Requirements: 1.1, 1.2, 1.5, 2.1, 3.1, 5.1, 6.1, 6.2
"""

import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock

from kdp_generator.pdf_builder import PDFBuilder
from kdp_generator.font_manager import FontManager


@pytest.fixture(scope="module", autouse=True)
def register_fonts():
    """Register fonts once for all tests in this module."""
    FontManager.register_fonts("fonts")


class TestPDFBuilder:
    """Test suite for PDFBuilder class."""
    
    def test_initialization(self):
        """Test PDF builder initialization with output path and title."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            assert builder.title == "Test Title"
            assert builder.current_page == 0
            assert builder.canvas is not None
            
            builder.save()
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_add_cover_page(self):
        """Test adding cover page (no page number increment)."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            # Cover page should not increment page number
            builder.add_cover_page("Test Title", "Test Topic")
            assert builder.current_page == 0
            
            builder.save()
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_add_instructions_page(self):
        """Test adding instructions page (no page number increment in builder)."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            # Instructions page doesn't increment current_page
            # (page numbering is handled by renderer)
            builder.add_instructions_page()
            assert builder.current_page == 0
            
            builder.save()
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_add_puzzle_page_increments_page_number(self):
        """Test that adding puzzle page increments page number."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            grid = [['A', 'B'], ['C', 'D']]
            words = ['AB', 'CD']
            
            builder.add_puzzle_page(grid, words, 1)
            assert builder.current_page == 1
            
            builder.add_puzzle_page(grid, words, 2)
            assert builder.current_page == 2
            
            builder.save()
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_add_solutions_page_increments_page_number(self):
        """Test that adding solutions page increments page number."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            grid = [['A', 'B'], ['C', 'D']]
            words = ['AB', 'CD']
            solution_positions = [[(0, 0), (0, 1)], [(1, 0), (1, 1)]]
            
            builder.add_solutions_page(grid, words, solution_positions, 1)
            assert builder.current_page == 1
            
            builder.add_solutions_page(grid, words, solution_positions, 2)
            assert builder.current_page == 2
            
            builder.save()
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_page_creation_order(self):
        """Test that pages are created in correct order."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            # Add pages in correct order
            builder.add_cover_page("Test Title", "Test Topic")
            assert builder.current_page == 0
            
            builder.add_instructions_page()
            assert builder.current_page == 0
            
            grid = [['A', 'B'], ['C', 'D']]
            words = ['AB', 'CD']
            solution_positions = [[(0, 0), (0, 1)], [(1, 0), (1, 1)]]
            
            # Add puzzle pages
            builder.add_puzzle_page(grid, words, 1)
            assert builder.current_page == 1
            
            builder.add_puzzle_page(grid, words, 2)
            assert builder.current_page == 2
            
            # Add solution pages
            builder.add_solutions_page(grid, words, solution_positions, 1)
            assert builder.current_page == 3
            
            builder.add_solutions_page(grid, words, solution_positions, 2)
            assert builder.current_page == 4
            
            builder.save()
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_save_creates_pdf_file(self):
        """Test that save() creates a PDF file."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            builder.add_cover_page("Test Title", "Test Topic")
            builder.save()
            
            # Verify file exists and has content
            assert os.path.exists(tmp_path)
            assert os.path.getsize(tmp_path) > 0
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_multiple_puzzles_and_solutions(self):
        """Test creating PDF with multiple puzzles and solutions."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            builder = PDFBuilder(tmp_path, "Test Title")
            
            builder.add_cover_page("Test Title", "Test Topic")
            builder.add_instructions_page()
            
            grid = [['A', 'B', 'C'], ['D', 'E', 'F'], ['G', 'H', 'I']]
            words = ['ABC', 'DEF', 'GHI']
            solution_positions = [
                [(0, 0), (0, 1), (0, 2)],
                [(1, 0), (1, 1), (1, 2)],
                [(2, 0), (2, 1), (2, 2)]
            ]
            
            # Add 3 puzzles
            for i in range(1, 4):
                builder.add_puzzle_page(grid, words, i)
            
            assert builder.current_page == 3
            
            # Add 3 solutions
            for i in range(1, 4):
                builder.add_solutions_page(grid, words, solution_positions, i)
            
            assert builder.current_page == 6
            
            builder.save()
            
            # Verify file exists
            assert os.path.exists(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
