"""Puzzle page renderer for KDP puzzle books."""

from reportlab.lib.pagesizes import letter


class PuzzlePageRenderer:
    """Renders puzzle page with grid and word list."""
    
    # Page dimensions
    PAGE_WIDTH, PAGE_HEIGHT = letter
    
    # Font sizes
    TITLE_SIZE = 24
    GRID_LETTER_SIZE = 12
    WORD_LIST_SIZE = 12
    PAGE_NUMBER_SIZE = 10
    
    # Grid layout
    GRID_CELL_SIZE = 22  # points
    GRID_START_Y_OFFSET = 120  # from top
    
    # Word list layout
    WORD_LIST_ROWS = 5
    WORD_LIST_START_X = 90
    WORD_LIST_START_Y = 260
    WORD_LIST_COL_WIDTH = 120
    WORD_LIST_ROW_HEIGHT = 18
    
    # Page number
    PAGE_NUMBER_Y = 30
    
    @staticmethod
    def _calculate_grid_position(grid_size: int, cell_size: int) -> tuple[float, float]:
        """
        Calculate centered grid position.
        
        Args:
            grid_size: Number of cells in grid
            cell_size: Size of each cell in points
            
        Returns:
            Tuple of (start_x, start_y) coordinates
        """
        grid_width = grid_size * cell_size
        start_x = (PuzzlePageRenderer.PAGE_WIDTH - grid_width) / 2
        start_y = PuzzlePageRenderer.PAGE_HEIGHT - PuzzlePageRenderer.GRID_START_Y_OFFSET
        return start_x, start_y
    
    @staticmethod
    def _draw_grid(pdf_canvas, grid: list[list[str]], start_x: float, start_y: float, 
                   cell_size: int) -> None:
        """
        Draw the puzzle grid.
        
        Args:
            pdf_canvas: ReportLab canvas object
            grid: 2D list of letters
            start_x: Starting x coordinate
            start_y: Starting y coordinate
            cell_size: Size of each cell in points
        """
        size = len(grid)
        
        pdf_canvas.setFont("Avenir", PuzzlePageRenderer.GRID_LETTER_SIZE)
        pdf_canvas.setFillColorRGB(0, 0, 0)
        
        for r, row in enumerate(grid):
            for c, letter in enumerate(row):
                x = start_x + c * cell_size + cell_size / 3
                y = start_y - r * cell_size - cell_size / 1.5
                pdf_canvas.drawString(x, y, letter)
    
    @staticmethod
    def _draw_word_list(pdf_canvas, words: list[str]) -> None:
        """
        Draw the word list below the grid.
        
        Args:
            pdf_canvas: ReportLab canvas object
            words: List of words to display
        """
        pdf_canvas.setFont("Avenir", PuzzlePageRenderer.WORD_LIST_SIZE)
        pdf_canvas.setFillColorRGB(0, 0, 0)
        
        for i, word in enumerate(words):
            col = i // PuzzlePageRenderer.WORD_LIST_ROWS
            row = i % PuzzlePageRenderer.WORD_LIST_ROWS
            
            x = PuzzlePageRenderer.WORD_LIST_START_X + col * PuzzlePageRenderer.WORD_LIST_COL_WIDTH
            y = PuzzlePageRenderer.WORD_LIST_START_Y - row * PuzzlePageRenderer.WORD_LIST_ROW_HEIGHT
            
            pdf_canvas.drawString(x, y, word)
    
    @staticmethod
    def render(pdf_canvas, grid: list[list[str]], words: list[str], 
               puzzle_number: int, page_number: int, title: str) -> None:
        """
        Draw puzzle page content.
        
        Layout:
        - Title: "PUZZLE #{number}" - AvenirBold 24pt, centered
        - Grid: Centered, 22pt cell spacing, Avenir 12pt
        - Word list: 5 rows, multiple columns, Avenir 12pt
        - Page number: Footer, centered
        
        Args:
            pdf_canvas: ReportLab canvas object
            grid: 2D list of letters
            words: List of words to find
            puzzle_number: Puzzle number for title
            page_number: Page number for footer
            title: Title text for the puzzle
        """
        # Title
        pdf_canvas.setFont("AvenirBold", PuzzlePageRenderer.TITLE_SIZE)
        pdf_canvas.drawCentredString(
            PuzzlePageRenderer.PAGE_WIDTH / 2,
            740,
            f"{title} #{puzzle_number}"
        )
        
        # Grid
        start_x, start_y = PuzzlePageRenderer._calculate_grid_position(
            len(grid), 
            PuzzlePageRenderer.GRID_CELL_SIZE
        )
        PuzzlePageRenderer._draw_grid(
            pdf_canvas, 
            grid, 
            start_x, 
            start_y, 
            PuzzlePageRenderer.GRID_CELL_SIZE
        )
        
        # Word list
        PuzzlePageRenderer._draw_word_list(pdf_canvas, words)
        
        # Page number
        pdf_canvas.setFont("Avenir", PuzzlePageRenderer.PAGE_NUMBER_SIZE)
        pdf_canvas.drawCentredString(
            PuzzlePageRenderer.PAGE_WIDTH / 2,
            PuzzlePageRenderer.PAGE_NUMBER_Y,
            str(page_number)
        )
