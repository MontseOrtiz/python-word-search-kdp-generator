"""Solutions page renderer for KDP puzzle books."""

from reportlab.lib.pagesizes import letter


class SolutionsPageRenderer:
    """Renders solutions page with highlighted answers."""
    
    # Page dimensions
    PAGE_WIDTH, PAGE_HEIGHT = letter
    
    # Font sizes
    TITLE_SIZE = 24
    GRID_LETTER_SIZE = 12
    PAGE_NUMBER_SIZE = 10
    
    # Grid layout
    GRID_CELL_SIZE = 22  # points
    GRID_START_Y_OFFSET = 120  # from top
    
    # Colors
    GRAY_RGB = (0.75, 0.75, 0.75)
    BLACK_RGB = (0, 0, 0)
    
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
        start_x = (SolutionsPageRenderer.PAGE_WIDTH - grid_width) / 2
        start_y = SolutionsPageRenderer.PAGE_HEIGHT - SolutionsPageRenderer.GRID_START_Y_OFFSET
        return start_x, start_y
    
    @staticmethod
    def _draw_grid_with_solutions(pdf_canvas, grid: list[list[str]], 
                                   solution_positions: list[list[tuple[int, int]]], 
                                   start_x: float, start_y: float, cell_size: int) -> None:
        """
        Draw the grid with solution highlighting.
        
        Args:
            pdf_canvas: ReportLab canvas object
            grid: 2D list of letters
            solution_positions: List of word positions (list of (row, col) tuples per word)
            start_x: Starting x coordinate
            start_y: Starting y coordinate
            cell_size: Size of each cell in points
        """
        size = len(grid)
        
        # Create set of solution positions for fast lookup
        solution_set = set()
        for word_positions in solution_positions:
            solution_set.update(word_positions)
        
        # Draw each letter
        for r, row in enumerate(grid):
            for c, letter in enumerate(row):
                x = start_x + c * cell_size + cell_size / 3
                y = start_y - r * cell_size - cell_size / 1.5
                
                if (r, c) in solution_set:
                    # Solution letter: bold and black
                    pdf_canvas.setFont("AvenirBold", SolutionsPageRenderer.GRID_LETTER_SIZE)
                    pdf_canvas.setFillColorRGB(*SolutionsPageRenderer.BLACK_RGB)
                else:
                    # Non-solution letter: regular and gray
                    pdf_canvas.setFont("Avenir", SolutionsPageRenderer.GRID_LETTER_SIZE)
                    pdf_canvas.setFillColorRGB(*SolutionsPageRenderer.GRAY_RGB)
                
                pdf_canvas.drawString(x, y, letter)
    
    @staticmethod
    def _draw_solution_lines(pdf_canvas, solution_positions: list[list[tuple[int, int]]], 
                             start_x: float, start_y: float, cell_size: int) -> None:
        """
        Draw lines connecting first and last letter of each solution word.
        
        Args:
            pdf_canvas: ReportLab canvas object
            solution_positions: List of word positions (list of (row, col) tuples per word)
            start_x: Starting x coordinate
            start_y: Starting y coordinate
            cell_size: Size of each cell in points
        """
        pdf_canvas.setStrokeColorRGB(*SolutionsPageRenderer.BLACK_RGB)
        pdf_canvas.setLineWidth(1)
        pdf_canvas.setLineCap(1)  # Round line caps
        
        for word_positions in solution_positions:
            if len(word_positions) < 2:
                continue
            
            # Get first and last position
            r1, c1 = word_positions[0]
            r2, c2 = word_positions[-1]
            
            # Calculate center of cells
            x1 = start_x + c1 * cell_size + cell_size / 2
            y1 = start_y - r1 * cell_size - cell_size / 2
            
            x2 = start_x + c2 * cell_size + cell_size / 2
            y2 = start_y - r2 * cell_size - cell_size / 2
            
            # Draw line
            pdf_canvas.line(x1, y1, x2, y2)
    
    @staticmethod
    def render(pdf_canvas, grid: list[list[str]], words: list[str],
               solution_positions: list[list[tuple[int, int]]], 
               puzzle_number: int, page_number: int, title: str) -> None:
        """
        Draw solutions page content.
        
        Layout:
        - Title: "SOLUTION #{number}" - AvenirBold 24pt, centered
        - Grid: Solution letters bold, others gray (0.75, 0.75, 0.75)
        - Lines: Connect first and last letter of each word
        - Page number: Footer, centered
        
        Args:
            pdf_canvas: ReportLab canvas object
            grid: 2D list of letters
            words: List of words (for reference, not displayed)
            solution_positions: List of word positions
            puzzle_number: Puzzle number for title
            page_number: Page number for footer
            title: Title for the puzzle
        """
        # Title
        pdf_canvas.setFont("AvenirBold", SolutionsPageRenderer.TITLE_SIZE)
        pdf_canvas.drawCentredString(
            SolutionsPageRenderer.PAGE_WIDTH / 2,
            740,
            f"SOLUTION {title} #{puzzle_number}"
        )
        
        # Calculate grid position
        start_x, start_y = SolutionsPageRenderer._calculate_grid_position(
            len(grid), 
            SolutionsPageRenderer.GRID_CELL_SIZE
        )
        
        # Draw grid with solution highlighting
        SolutionsPageRenderer._draw_grid_with_solutions(
            pdf_canvas, 
            grid, 
            solution_positions,
            start_x, 
            start_y, 
            SolutionsPageRenderer.GRID_CELL_SIZE
        )
        
        # Draw solution lines
        SolutionsPageRenderer._draw_solution_lines(
            pdf_canvas,
            solution_positions,
            start_x,
            start_y,
            SolutionsPageRenderer.GRID_CELL_SIZE
        )
        
        # Page number
        pdf_canvas.setFont("Avenir", SolutionsPageRenderer.PAGE_NUMBER_SIZE)
        pdf_canvas.setFillColorRGB(*SolutionsPageRenderer.BLACK_RGB)
        pdf_canvas.drawCentredString(
            SolutionsPageRenderer.PAGE_WIDTH / 2,
            SolutionsPageRenderer.PAGE_NUMBER_Y,
            str(page_number)
        )
