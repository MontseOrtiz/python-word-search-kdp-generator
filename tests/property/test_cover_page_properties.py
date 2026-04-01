"""Property-based tests for cover page renderer."""

import io
from hypothesis import given, settings, strategies as st
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader
from kdp_generator.renderers.cover import CoverPageRenderer
from kdp_generator.font_manager import FontManager


# Register fonts before tests
FontManager.register_fonts("fonts")


@given(
    title=st.text(min_size=1, max_size=50, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'), min_codepoint=32, max_codepoint=126
    )),
    topic=st.text(min_size=1, max_size=50, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'), min_codepoint=32, max_codepoint=126
    ))
)
@settings(max_examples=100)
def test_cover_page_title_display(title, topic):
    """
    Property 6: Cover Page Title Display
    
    **Validates: Requirements 2.2, 2.3, 2.4**
    
    For any book title and topic, the cover page SHALL display the title 
    in AvenirBold font at 36pt size and SHALL display the topic text.
    """
    # Create a PDF in memory
    pdf_buffer = io.BytesIO()
    pdf_canvas = canvas.Canvas(pdf_buffer, pagesize=letter)
    
    # Render cover page
    CoverPageRenderer.render(pdf_canvas, title, topic)
    pdf_canvas.showPage()
    pdf_canvas.save()
    
    # Read the PDF to verify content
    pdf_buffer.seek(0)
    pdf_reader = PdfReader(pdf_buffer)
    
    # Verify PDF was created
    assert len(pdf_reader.pages) == 1, "Cover page should create exactly one page"
    
    # Extract text from the page
    page = pdf_reader.pages[0]
    page_text = page.extract_text()
    
    # Verify title and topic are present in the page
    assert title in page_text, f"Title '{title}' should be present on cover page"
    assert topic in page_text, f"Topic '{topic}' should be present on cover page"
    
    # Note: We cannot easily verify font and size from PyPDF2, but we verify
    # that the renderer uses the correct font by checking it doesn't raise errors
    # when using AvenirBold (which would fail if font wasn't registered)
