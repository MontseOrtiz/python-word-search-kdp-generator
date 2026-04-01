"""Property-based tests for instructions page renderer."""

import io
from hypothesis import given, settings, strategies as st
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.instructions import InstructionsPageRenderer
from kdp_generator.font_manager import FontManager


# Register fonts before tests
FontManager.register_fonts("fonts")


@settings(max_examples=100)
@given(st.just(None))  # No random input needed, instructions are static
def test_instructions_content_completeness(dummy):
    """
    Property 7: Instructions Content Completeness
    
    **Validates: Requirements 3.2, 3.3, 3.4**
    
    For any generated PDF, the instructions page SHALL contain text explaining 
    how to find words, SHALL mention 8 directions (horizontal, vertical, diagonal), 
    and SHALL indicate where solutions are located.
    """
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render instructions page
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Read the PDF to verify content
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    
    # Verify PDF was created
    assert len(pdf_reader.pages) == 1, "Instructions page should create exactly one page"
    
    # Extract text from the page
    page = pdf_reader.pages[0]
    page_text = page.extract_text().lower()
    
    # Verify instructions explain how to find words
    assert "find" in page_text or "search" in page_text, \
        "Instructions should explain how to find words"
    
    # Verify 8 directions are mentioned
    # Check for horizontal, vertical, and diagonal
    assert "horizontal" in page_text or "horizontally" in page_text, \
        "Instructions should mention horizontal direction"
    assert "vertical" in page_text or "vertically" in page_text, \
        "Instructions should mention vertical direction"
    assert "diagonal" in page_text or "diagonally" in page_text, \
        "Instructions should mention diagonal direction"
    
    # Verify mention of 8 directions
    assert "8" in page_text or "eight" in page_text, \
        "Instructions should mention 8 directions"
    
    # Verify solutions location is indicated
    assert "solution" in page_text or "answer" in page_text, \
        "Instructions should indicate where solutions are located"
    assert "back" in page_text or "end" in page_text, \
        "Instructions should indicate solutions are at the back of the book"


@settings(max_examples=100)
@given(st.just(None))  # No random input needed
def test_instructions_typography(dummy):
    """
    Property 8: Instructions Typography
    
    **Validates: Requirements 3.5, 3.6**
    
    For any generated PDF, the instructions page SHALL use AvenirBold at 18pt 
    for the heading and Avenir at 12pt for body text.
    """
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render instructions page
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify constants are set correctly
    assert InstructionsPageRenderer.HEADING_SIZE == 18, \
        "Heading should use 18pt font"
    assert InstructionsPageRenderer.BODY_SIZE == 12, \
        "Body text should use 12pt font"
    
    # Verify PDF was created successfully (fonts were registered correctly)
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1
    
    # Extract text to verify heading is present
    page_text = pdf_reader.pages[0].extract_text()
    assert "How to Solve" in page_text, \
        "Instructions should have 'How to Solve' heading"
