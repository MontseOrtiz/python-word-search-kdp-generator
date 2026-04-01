"""Main entry point for KDP Puzzle Generator.

This module orchestrates the complete KDP puzzle book generation process:
- Loading configuration and word sources
- Registering fonts
- Generating puzzles
- Building the complete PDF with all sections
"""

import sys
import os
import random
from pathlib import Path

from kdp_generator.config_loader import ConfigLoader
from kdp_generator.word_loader import WordLoader
from kdp_generator.font_manager import FontManager
from kdp_generator.output_manager import OutputManager
from kdp_generator.puzzle_generator import PuzzleGenerator
from kdp_generator.pdf_builder import PDFBuilder


def main():
    """Main entry point for KDP puzzle book generation."""
    
    # Parse command-line arguments
    if len(sys.argv) != 3:
        print("Usage: python -m kdp_generator.main <config_file> <word_source_file>")
        print("Example: python -m kdp_generator.main config/book.json words/animals.txt")
        sys.exit(1)
    
    config_file = sys.argv[1]
    word_source_file = sys.argv[2]
    
    try:
        # Load and validate configuration
        print("Loading configuration...")
        config = ConfigLoader.load_config(config_file)
        
        title = config['title']
        grid_size = config['grid_size']
        words_per_puzzle = config['words_per_puzzle']
        total_puzzles = config['total_puzzles']
        
        print(f"Generating KDP puzzle book...")
        print(f"- Title: {title}")
        print(f"- Grid size: {grid_size}x{grid_size}")
        print(f"- Words per puzzle: {words_per_puzzle}")
        print(f"- Total puzzles: {total_puzzles}")
        print()
        
        # Load and filter words
        print("Loading word source...")
        all_words = WordLoader.load_words(word_source_file)
        filtered_words = WordLoader.filter_words_by_size(all_words, grid_size)
        
        # Validate we have at least some words (we can resample if needed)
        if len(filtered_words) == 0:
            raise ValueError("Error: No words available after filtering by grid size")
        
        print(f"Loaded {len(filtered_words)} words (filtered from {len(all_words)} total)")
        print()
        
        # Register fonts
        print("Registering fonts...")
        fonts_dir = "fonts"
        FontManager.register_fonts(fonts_dir)
        
        # Extract topic from word source filename
        topic = Path(word_source_file).stem
        
        # Create output path
        output_path = OutputManager.create_output_path(topic, title)
        
        # Initialize PDF builder
        pdf_builder = PDFBuilder(output_path, title)
        
        # Add cover page
        print("Creating cover page...")
        pdf_builder.add_cover_page(title, topic.upper())
        
        # Add instructions page
        print("Creating instructions page...")
        pdf_builder.add_instructions_page()
        
        # Generate all puzzles
        print()
        puzzles_data = []
        
        for i in range(total_puzzles):
            print(f"Generating puzzle {i + 1}/{total_puzzles}...")
            
            # Select words for this puzzle
            # If we have more words than needed, randomly sample
            # If we have fewer words than needed, resample with replacement
            if len(filtered_words) >= words_per_puzzle:
                puzzle_words = random.sample(filtered_words, words_per_puzzle)
            else:
                # Resample with replacement when we don't have enough unique words
                puzzle_words = random.choices(filtered_words, k=words_per_puzzle)
            
            # Generate puzzle
            grid, solution_positions = PuzzleGenerator.generate_puzzle(
                puzzle_words, 
                grid_size
            )
            
            # Store puzzle data for later solution page generation
            puzzles_data.append({
                'grid': grid,
                'words': puzzle_words,
                'solution_positions': solution_positions,
                'number': i + 1
            })
            
            # Add puzzle page
            pdf_builder.add_puzzle_page(grid, puzzle_words, i + 1)
        
        print()
        print("Creating solution pages...")
        
        # Add all solution pages after all puzzle pages
        for puzzle_data in puzzles_data:
            pdf_builder.add_solutions_page(
                puzzle_data['grid'],
                puzzle_data['words'],
                puzzle_data['solution_positions'],
                puzzle_data['number']
            )
        
        # Save PDF
        print("Saving PDF...")
        pdf_builder.save()
        
        # Output success message with file path
        print()
        print(f"✅ KDP book generated: {output_path}")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: Unexpected error occurred: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
