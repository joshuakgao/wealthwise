"""Test Open Router interface."""

from pathlib import Path

from backend.utils.open_router import OpenRouter

open_router = OpenRouter()


def test_chat():
    """Test chat function's ability to take text, pdfs, and images."""
    response = open_router.chat(
        "How many pages does the document have?",
        context="You are a helpful assistant that response concisely.",
        pdf_path=Path("backend/assets/test_assets/sample.pdf"),
        images=Path("backend/assets/test_assets/sample.png"),
    )
    assert len(response) > 0
    assert "3" or "three" in response.lower()
