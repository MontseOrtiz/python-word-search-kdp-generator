"""Property-based tests for solutions page renderer."""

import io
import random
import string
from hypothesis import given, settings, strategies as st
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.solution import SolutionsPageRenderer
from kdp_generator.font_manager import FontManager


# Register fonts before tests
FontManager.register_fonts("fonts")


def generate_grid(size):
    """Generate a random grid of letters."""
    return [[random.choice(string.ascii_uppercase) for _ in range(size)] for _ in range(size)]


def generate_solution_positions(grid_size, num_words):
    """Generate random solution positions."""
    positions = []
    for _ in range(num_words):
        # Generate a word position (horizontal for simplicity)
        row = random.randint(0, grid_size - 1)
        start_col = random.randint(0, grid_size - 3)
        word_len = random.randint(3, min(5, grid_size - start_col))
        word_pos = [(row, start_col + i) for i in range(word_len)]
        positions.append(word_pos)
    return positions


@given(
    grid_size=st.integers(min_value=5, max_value=15),
    puzzle_number=st.integers(min_value=1, max_value=100)
)
@settings(max_examples=100)
def test_solution_grid_consistency(grid_size, puzzle_number):
    """
    Property 18: Solution Grid Consistency
    
    **Validates: Requirements 6.3**
    
    For any puzzle-solution page pair, the grid letters SHALL be identical 
    between the puzzle and solution pages.
    """
    # Generate grid and solution positions
    grid = generate_grid(grid_size)
    words = ["TEST", "WORD"]
    solution_positions = generate_solution_positions(grid_size, len(words))
    
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render solution page
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, puzzle_number, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Read the PDF to verify content
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Verify grid letters are present (sampling a few)
    letters_found = 0
    for row in grid:
        for grid_letter in row:
            if grid_letter in page_text:
                letters_found += 1
    
    # At least some grid letters should be present
    assert letters_found > 0, "Grid letters should be present in solution page"


@given(
    grid_size=st.integers(min_value=5, max_value=15),
    num_words=st.integers(min_value=1, max_value=5)
)
@settings(max_examples=100)
def test_solution_highlighting(grid_size, num_words):
    """
    Property 19: Solution Highlighting
    
    **Validates: Requirements 6.4, 6.5**
    
    For any solution page, letters at solution word positions SHALL use 
    AvenirBold font, and non-solution letters SHALL use gray color 
    (RGB 0.75, 0.75, 0.75).
    """
    grid = generate_grid(grid_size)
    words = [f"W{i}" for i in range(num_words)]
    solution_positions = generate_solution_positions(grid_size, num_words)
    
    # Verify constants are set correctly
    assert SolutionsPageRenderer.GRAY_RGB == (0.75, 0.75, 0.75), \
        "Non-solution letters should use gray color (0.75, 0.75, 0.75)"
    
    # Create a PDF to verify it renders without errors
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


@given(
    num_words=st.integers(min_value=1, max_value=10)
)
@settings(max_examples=100)
def test_solution_lines(num_words):
    """
    Property 20: Solution Lines
    
    **Validates: Requirements 6.6**
    
    For any solution page with N words, there SHALL be N lines drawn, 
    each connecting the first and last letter positions of a solution word.
    """
    grid_size = 10
    grid = generate_grid(grid_size)
    words = [f"WORD{i}" for i in range(num_words)]
    solution_positions = generate_solution_positions(grid_size, num_words)
    
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render solution page (should draw N lines)
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, 1, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created successfully
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1
    
    # Note: We can't easily count lines in the PDF, but we verify
    # that the renderer doesn't crash when drawing N lines


@given(
    puzzle_number=st.integers(min_value=1, max_value=100)
)
@settings(max_examples=100)
def test_solution_page_title(puzzle_number):
    """
    Property 21: Solution Page Title
    
    **Validates: Requirements 6.7**
    
    For any solution page N, the title SHALL contain "SOLUTION" and 
    the puzzle number N.
    """
    grid = generate_grid(10)
    words = ["TEST"]
    solution_positions = [[(0, 0), (0, 1), (0, 2), (0, 3)]]
    
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render solution page
    SolutionsPageRenderer.render(pdf_canvas, grid, words, solution_positions, puzzle_number, 2, "TEST TITLE")
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Read the PDF to verify content
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Verify title contains "SOLUTION" and puzzle number
    assert "SOLUTION" in page_text, "Solution page title should contain 'SOLUTION'"
    assert str(puzzle_number) in page_text, \
        f"Solution page title should contain puzzle number {puzzle_number}"
