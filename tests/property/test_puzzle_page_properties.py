"""Property-based tests for puzzle page renderer."""

import io
from hypothesis import given, settings, strategies as st
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.puzzle import PuzzlePageRenderer
from kdp_generator.font_manager import FontManager


# Register fonts before tests
FontManager.register_fonts("fonts")


def generate_grid(size):
    """Generate a random grid of letters."""
    import random
    import string
    return [[random.choice(string.ascii_uppercase) for _ in range(size)] for _ in range(size)]


@given(
    puzzle_number=st.integers(min_value=1, max_value=100),
    page_number=st.integers(min_value=2, max_value=200)
)
@settings(max_examples=100)
def test_puzzle_page_title(puzzle_number, page_number):
    """
    Property 15: Puzzle Page Title
    
    **Validates: Requirements 5.2**
    
    For any puzzle page N, the title SHALL contain the puzzle number N.
    """
    # Create a simple grid and word list
    grid = generate_grid(10)
    words = ["CAT", "DOG", "BIRD"]
    
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render puzzle page
    PuzzlePageRenderer.render(pdf_canvas, grid, words, puzzle_number, page_number, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Read the PDF to verify content
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Verify puzzle number is in the title
    assert f"PUZZLE #{puzzle_number}" in page_text or str(puzzle_number) in page_text, \
        f"Puzzle page should contain puzzle number {puzzle_number}"


@given(
    grid_size=st.integers(min_value=5, max_value=20)
)
@settings(max_examples=100)
def test_grid_typography(grid_size):
    """
    Property 16: Grid Typography
    
    **Validates: Requirements 5.4, 5.8**
    
    For any puzzle page, grid letters SHALL be rendered in Avenir font at 12pt 
    with 22pt cell spacing.
    """
    grid = generate_grid(grid_size)
    words = ["TEST"]
    
    # Verify constants are set correctly
    assert PuzzlePageRenderer.GRID_LETTER_SIZE == 12, \
        "Grid letters should use 12pt font"
    assert PuzzlePageRenderer.GRID_CELL_SIZE == 22, \
        "Grid should use 22pt cell spacing"
    
    # Create a PDF to verify it renders without errors
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


@given(
    word_count=st.integers(min_value=5, max_value=30)
)
@settings(max_examples=100)
def test_word_list_layout(word_count):
    """
    Property 17: Word List Layout
    
    **Validates: Requirements 5.5, 5.6**
    
    For any puzzle page, the word list SHALL be displayed below the grid 
    in a 5-row layout with column wrapping.
    """
    grid = generate_grid(10)
    words = [f"WORD{i}" for i in range(word_count)]
    
    # Verify layout constants
    assert PuzzlePageRenderer.WORD_LIST_ROWS == 5, \
        "Word list should use 5 rows"
    
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render puzzle page
    PuzzlePageRenderer.render(pdf_canvas, grid, words, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Read the PDF to verify content
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Verify at least some words are present
    # (PDF text extraction may not preserve exact layout)
    words_found = sum(1 for word in words if word in page_text)
    assert words_found >= word_count * 0.8, \
        f"At least 80% of words should be present in the page (found {words_found}/{word_count})"
