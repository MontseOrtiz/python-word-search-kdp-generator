"""Cover page renderer for KDP puzzle books."""

from reportlab.lib.pagesizes import letter


class CoverPageRenderer:
    """Renders cover page with title and decorative elements."""
    
    # Page dimensions
    PAGE_WIDTH, PAGE_HEIGHT = letter
    
    # Font sizes
    TITLE_SIZE = 36
    TOPIC_SIZE = 18
    DECORATIVE_SIZE = 14
    
    @staticmethod
    def render(pdf_canvas, title: str, topic: str) -> None:
        """
        Draw cover page content.
        
        Layout:
        - Title: AvenirBold 36pt, centered, upper third
        - Topic: Avenir 18pt, centered, below title
        - Decorative text: Avenir 14pt, centered, lower section
        
        Args:
            pdf_canvas: ReportLab canvas object
            title: Book title to display
            topic: Topic or theme to display
        """
        # Title - centered in upper third (around y=550)
        pdf_canvas.setFont("AvenirBold", CoverPageRenderer.TITLE_SIZE)
        title_y = CoverPageRenderer.PAGE_HEIGHT * 2 / 3
        pdf_canvas.drawCentredString(
            CoverPageRenderer.PAGE_WIDTH / 2,
            title_y,
            title
        )
        
        # Topic - centered below title
        pdf_canvas.setFont("Avenir", CoverPageRenderer.TOPIC_SIZE)
        topic_y = title_y - 60
        pdf_canvas.drawCentredString(
            CoverPageRenderer.PAGE_WIDTH / 2,
            topic_y,
            topic
        )
        
        # Decorative text - centered in lower section
        pdf_canvas.setFont("Avenir", CoverPageRenderer.DECORATIVE_SIZE)
        decorative_y = CoverPageRenderer.PAGE_HEIGHT / 3
        decorative_text = "Word Search Puzzles"
        pdf_canvas.drawCentredString(
            CoverPageRenderer.PAGE_WIDTH / 2,
            decorative_y,
            decorative_text
        )
        
        # Additional decorative text
        decorative_y2 = decorative_y - 30
        decorative_text2 = "Hours of Fun and Entertainment"
        pdf_canvas.drawCentredString(
            CoverPageRenderer.PAGE_WIDTH / 2,
            decorative_y2,
            decorative_text2
        )
