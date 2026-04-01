"""Test to verify project structure is set up correctly."""

import os
import sys


def test_kdp_generator_package_exists():
    """Verify kdp_generator package directory exists."""
    assert os.path.isdir("kdp_generator")
    assert os.path.isfile("kdp_generator/__init__.py")


def test_renderers_subdirectory_exists():
    """Verify kdp_generator/renderers subdirectory exists."""
    assert os.path.isdir("kdp_generator/renderers")
    assert os.path.isfile("kdp_generator/renderers/__init__.py")


def test_test_directories_exist():
    """Verify all test directories exist."""
    assert os.path.isdir("tests/unit")
    assert os.path.isdir("tests/property")
    assert os.path.isdir("tests/integration")
    assert os.path.isfile("tests/unit/__init__.py")
    assert os.path.isfile("tests/property/__init__.py")
    assert os.path.isfile("tests/integration/__init__.py")


def test_requirements_file_exists():
    """Verify requirements.txt exists with required dependencies."""
    assert os.path.isfile("requirements.txt")
    
    with open("requirements.txt", "r") as f:
        content = f.read()
    
    # Check for required dependencies
    assert "reportlab" in content
    assert "hypothesis" in content
    assert "pytest" in content
    assert "PyPDF2" in content


def test_can_import_kdp_generator():
    """Verify kdp_generator package can be imported."""
    import kdp_generator
    assert hasattr(kdp_generator, "__version__")
