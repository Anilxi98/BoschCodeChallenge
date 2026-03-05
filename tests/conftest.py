"""
Pytest configuration and fixtures.
"""

import pytest
from pathlib import Path


@pytest.fixture
def docs_path():
    """Get the path to the documents directory."""
    return Path("docs")


@pytest.fixture
def test_questions_path():
    """Get the path to the test questions CSV."""
    return Path("csv/test-questions.csv")
