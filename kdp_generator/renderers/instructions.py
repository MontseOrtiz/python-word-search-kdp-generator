"""Instructions page renderer for KDP puzzle books."""

from reportlab.lib.pagesizes import letter


class InstructionsPageRenderer:
    """Renders instructions page with puzzle-solving guidance."""
    
    # Page dimensions
    PAGE_WIDTH, PAGE_HEIGHT = letter
    
    # Font sizes
    HEADING_SIZE = 18
    BODY_SIZE = 12
    PAGE_NUMBER_SIZE = 10
    
    # Layout positions
    HEADING_Y = 650
    BODY_START_Y = 600
    LINE_SPACING = 20
    MARGIN_X = 72  # 1 inch margin
    PAGE_NUMBER_Y = 30
    
    @staticmethod
    def render(pdf_canvas) -> None:
        """
        Draw instructions page content.
        
        Layout:
        - Heading: "How to Solve" - AvenirBold 18pt
        - Body text: Avenir 12pt, left-aligned
        - Content: 8-direction explanation, solution location
        - Page number: 1
        
        Args:
            pdf_canvas: ReportLab canvas object
        """
        # Heading
        pdf_canvas.setFont("AvenirBold", InstructionsPageRenderer.HEADING_SIZE)
        pdf_canvas.drawString(
            InstructionsPageRenderer.MARGIN_X,
            InstructionsPageRenderer.HEADING_Y,
            "How to Solve"
        )
        
        # Body text
        pdf_canvas.setFont("Avenir", InstructionsPageRenderer.BODY_SIZE)
        
        # Instructions content
        instructions = [
            "Welcome to this word search puzzle book!",
            "",
            "To solve each puzzle:",
            "",
            "1. Look at the word list below each grid",
            "",
            "2. Find each word hidden in the letter grid",
            "",
            "3. Words can appear in 8 different directions:",
            "   - Horizontally (left to right or right to left)",
            "   - Vertically (top to bottom or bottom to top)",
            "   - Diagonally (in all four diagonal directions)",
            "",
            "4. Circle or highlight each word as you find it",
            "",
            "5. All words use only straight lines (no curves or bends)",
            "",
            "Solutions for all puzzles can be found at the back of this book.",
        ]
        
        y_position = InstructionsPageRenderer.BODY_START_Y
        for line in instructions:
            pdf_canvas.drawString(
                InstructionsPageRenderer.MARGIN_X,
                y_position,
                line
            )
            y_position -= InstructionsPageRenderer.LINE_SPACING
        
        # Page number (page 1)
        pdf_canvas.setFont("Avenir", InstructionsPageRenderer.PAGE_NUMBER_SIZE)
        pdf_canvas.drawCentredString(
            InstructionsPageRenderer.PAGE_WIDTH / 2,
            InstructionsPageRenderer.PAGE_NUMBER_Y,
            "1"
        )
