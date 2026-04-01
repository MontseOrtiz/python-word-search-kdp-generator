"""Unit tests for puzzle page renderer."""

import io
import pytest
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.puzzle import PuzzlePageRenderer
from kdp_generator.font_manager import FontManager


@pytest.fixture(scope="module", autouse=True)
def setup_fonts():
    """Register fonts before running tests."""
    FontManager.register_fonts("fonts")


def test_puzzle_page_layout():
    """Test that puzzle page is created with correct layout."""
    grid = [["A", "B", "C"], ["D", "E", "F"], ["G", "H", "I"]]
    words = ["ABC", "DEF", "GHI"]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should not raise any exceptions
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


def test_title_rendering_with_puzzle_number():
    """Test that title includes puzzle number."""
    grid = [["A", "B"], ["C", "D"]]
    words = ["AB", "CD"]
    puzzle_number = 42
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    PuzzlePageRenderer.render(pdf_canvas, grid, words, puzzle_number, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    assert "TEST TITLE" in page_text
    assert str(puzzle_number) in page_text


def test_grid_rendering():
    """Test that grid is rendered correctly."""
    grid = [["X", "Y", "Z"], ["A", "B", "C"], ["D", "E", "F"]]
    words = ["XYZ"]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Check that grid letters are present
    assert "X" in page_text
    assert "Y" in page_text
    assert "Z" in page_text


def test_word_list_formatting():
    """Test that word list is formatted correctly."""
    grid = [["A", "B"], ["C", "D"]]
    words = ["APPLE", "BANANA", "CHERRY", "DATE", "ELDERBERRY"]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Check that words are present
    for word in words:
        assert word in page_text


def test_page_number_rendering():
    """Test that page number is rendered."""
    grid = [["A", "B"], ["C", "D"]]
    words = ["AB"]
    page_number = 15
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, page_number, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    assert str(page_number) in page_text


def test_constants():
    """Test that layout constants are set correctly."""
    assert PuzzlePageRenderer.TITLE_SIZE == 24
    assert PuzzlePageRenderer.GRID_LETTER_SIZE == 12
    assert PuzzlePageRenderer.WORD_LIST_SIZE == 12
    assert PuzzlePageRenderer.GRID_CELL_SIZE == 22
    assert PuzzlePageRenderer.WORD_LIST_ROWS == 5


def test_large_grid():
    """Test rendering with a larger grid."""
    grid = [[chr(65 + (i + j) % 26) for j in range(15)] for i in range(15)]
    words = ["TEST", "WORD", "SEARCH"]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should handle larger grids without errors
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


def test_many_words():
    """Test rendering with many words."""
    grid = [["A", "B"], ["C", "D"]]
    words = [f"WORD{i}" for i in range(25)]
    
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should handle many words with column wrapping
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1
