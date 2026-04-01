"""PDF builder orchestrator for KDP puzzle books."""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from kdp_generator.renderers.cover import CoverPageRenderer
from kdp_generator.renderers.instructions import InstructionsPageRenderer
from kdp_generator.renderers.puzzle import PuzzlePageRenderer
from kdp_generator.renderers.solution import SolutionsPageRenderer


class PDFBuilder:
    """Assembles complete KDP-ready PDF document."""
    
    def __init__(self, output_path: str, title: str):
        """
        Initialize PDF builder.
        
        Args:
            output_path: Path for output PDF file
            title: Book title for metadata
        """
        self.canvas = canvas.Canvas(output_path, pagesize=letter)
        self.canvas.setTitle(title)
        self.title = title
        self.current_page = 0  # Page number (excluding cover)
        
    def add_cover_page(self, title: str, topic: str) -> None:
        """
        Render cover page (no page number).
        
        Args:
            title: Book title to display
            topic: Topic or theme to display
        """
        CoverPageRenderer.render(self.canvas, title, topic)
        self.canvas.showPage()
        
    def add_instructions_page(self) -> None:
        """Render instructions page (page 1)."""
        InstructionsPageRenderer.render(self.canvas)
        self.canvas.showPage()
        
    def add_puzzle_page(self, grid: list[list[str]], words: list[str],
                        puzzle_number: int) -> None:
        """
        Render puzzle page with grid and word list.

        Args:
            grid: 2D list of letters
            words: List of words to find
            puzzle_number: Puzzle number for title
        """
        self.current_page += 1
        PuzzlePageRenderer.render(
            self.canvas, 
            grid, 
            words, 
            puzzle_number, 
            self.current_page,
            self.title
        )
        self.canvas.showPage()
        
    def add_solutions_page(self, grid: list[list[str]], words: list[str],
                           solution_positions: list[list[tuple[int, int]]], 
                           puzzle_number: int) -> None:
        """
        Render solutions page with highlighted answers.
        
        Args:
            grid: 2D list of letters
            words: List of words (for reference)
            solution_positions: List of word positions
            puzzle_number: Puzzle number for title
        """
        self.current_page += 1
        SolutionsPageRenderer.render(
            self.canvas,
            grid,
            words,
            solution_positions,
            puzzle_number,
            self.current_page,
            self.title
        )
        self.canvas.showPage()
        
    def save(self) -> None:
        """Save and close PDF file."""
        self.canvas.save()
