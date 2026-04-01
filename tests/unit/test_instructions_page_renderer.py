"""Unit tests for instructions page renderer."""

import io
import pytest
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.instructions import InstructionsPageRenderer
from kdp_generator.font_manager import FontManager


@pytest.fixture(scope="module", autouse=True)
def setup_fonts():
    """Register fonts before running tests."""
    FontManager.register_fonts("fonts")


def test_instructions_page_layout():
    """Test that instructions page is created with correct layout."""
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Should not raise any exceptions
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Verify PDF was created
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    assert len(pdf_reader.pages) == 1


def test_heading_rendering():
    """Test that heading is rendered correctly."""
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    assert "How to Solve" in page_text


def test_body_text_rendering():
    """Test that body text is rendered correctly."""
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Check for key instruction phrases
    assert "word" in page_text.lower()
    assert "find" in page_text.lower() or "search" in page_text.lower()


def test_eight_directions_mentioned():
    """Test that 8 directions are mentioned."""
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text().lower()
    
    # Check for direction mentions
    assert "horizontal" in page_text or "horizontally" in page_text
    assert "vertical" in page_text or "vertically" in page_text
    assert "diagonal" in page_text or "diagonally" in page_text
    assert "8" in page_text or "eight" in page_text


def test_solutions_location_mentioned():
    """Test that solutions location is mentioned."""
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text().lower()
    
    # Check that solutions are mentioned
    assert "solution" in page_text or "answer" in page_text


def test_font_sizes():
    """Test that correct font sizes are used."""
    # Verify constants are set correctly
    assert InstructionsPageRenderer.HEADING_SIZE == 18
    assert InstructionsPageRenderer.BODY_SIZE == 12
    assert InstructionsPageRenderer.PAGE_NUMBER_SIZE == 10


def test_page_number_rendering():
    """Test that page number 1 is rendered."""
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    InstructionsPageRenderer.render(pdf_canvas)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    page_text = pdf_reader.pages[0].extract_text()
    
    # Page number 1 should be present
    assert "1" in page_text
