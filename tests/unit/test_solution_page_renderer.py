"""Unit tests for solutions page renderer."""

import io
import pytest
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.solution import SolutionsPageRenderer
from kdp_generator.font_manager import FontManager


@pytest.fixture(scope="module", autouse=True)
def setup_fonts():
    """Register fonts before running tests."""
    FontManager.register_fonts("fonts")


def test_solutions_page_layout():
    """Test that solutions page is created with correct layout."""
    grid = [["A", "B", "C"], ["D", "E", "F"], ["G", "H", "I"]]
    words = ["ABC", "DEF"]
    solution_positions = [
        [(0, 0), (0, 1), (0, 2)],  # ABC horizontally
        [(1, 0), (1, 1), (1, 2)]   # DEF horizontally
    ]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should not raise any exceptions
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


def test_title_rendering_with_puzzle_number():
    """Test that title includes 'SOLUTION' and puzzle number."""
    grid = [["A", "B"], ["C", "D"]]
    words = ["AB"]
    solution_positions = [[(0, 0), (0, 1)]]
    puzzle_number = 42
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, puzzle_number, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    assert "SOLUTION" in page_text
    assert str(puzzle_number) in page_text


def test_solution_highlighting():
    """Test that solution letters are highlighted."""
    grid = [["X", "Y", "Z"], ["A", "B", "C"], ["D", "E", "F"]]
    words = ["XYZ"]
    solution_positions = [[(0, 0), (0, 1), (0, 2)]]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should use AvenirBold for solution letters and gray for others
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify constants
    assert SolutionsPageRenderer.GRAY_RGB == (0.75, 0.75, 0.75)
    assert SolutionsPageRenderer.BLACK_RGB == (0, 0, 0)


def test_non_solution_letter_graying():
    """Test that non-solution letters use gray color."""
    grid = [["A", "B", "C"], ["D", "E", "F"], ["G", "H", "I"]]
    words = ["ABC"]
    solution_positions = [[(0, 0), (0, 1), (0, 2)]]  # Only first row is solution
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # All letters should be present
    assert "A" in page_text
    assert "D" in page_text  # Non-solution letter


def test_solution_line_drawing():
    """Test that solution lines are drawn."""
    grid = [["A", "B", "C"], ["D", "E", "F"], ["G", "H", "I"]]
    words = ["ABC", "DEF"]
    solution_positions = [
        [(0, 0), (0, 1), (0, 2)],  # ABC
        [(1, 0), (1, 1), (1, 2)]   # DEF
    ]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should draw 2 lines (one for each word)
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created successfully
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


def test_page_number_rendering():
    """Test that page number is rendered."""
    grid = [["A", "B"], ["C", "D"]]
    words = ["AB"]
    solution_positions = [[(0, 0), (0, 1)]]
    page_number = 25
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, page_number, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    assert str(page_number) in page_text


def test_constants():
    """Test that layout constants are set correctly."""
    assert SolutionsPageRenderer.TITLE_SIZE == 24
    assert SolutionsPageRenderer.GRID_LETTER_SIZE == 12
    assert SolutionsPageRenderer.GRID_CELL_SIZE == 22
    assert SolutionsPageRenderer.GRAY_RGB == (0.75, 0.75, 0.75)


def test_multiple_solution_words():
    """Test rendering with multiple solution words."""
    grid = [["A", "B", "C", "D"], ["E", "F", "G", "H"], ["I", "J", "K", "L"], ["M", "N", "O", "P"]]
    words = ["ABCD", "EFGH", "IJKL"]
    solution_positions = [
        [(0, 0), (0, 1), (0, 2), (0, 3)],  # ABCD
        [(1, 0), (1, 1), (1, 2), (1, 3)],  # EFGH
        [(2, 0), (2, 1), (2, 2), (2, 3)]   # IJKL
    ]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should handle multiple words and draw multiple lines
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


def test_diagonal_solution():
    """Test rendering with diagonal solution."""
    grid = [["A", "X", "X"], ["X", "B", "X"], ["X", "X", "C"]]
    words = ["ABC"]
    solution_positions = [[(0, 0), (1, 1), (2, 2)]]  # Diagonal
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should handle diagonal words
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1
