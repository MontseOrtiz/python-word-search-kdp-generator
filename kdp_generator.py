#!/usr/bin/env python3
"""Command-line interface wrapper for KDP Puzzle Generator.

This script provides a convenient entry point for running the KDP puzzle
generator from the command line.

Usage:
    python kdp_generator.py <config_file> <word_source_file>
    
Example:
    python kdp_generator.py config/book.json words/animals.txt
"""

from kdp_generator.main import main

if __name__ == "__main__":
    main()
