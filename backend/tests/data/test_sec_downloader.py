"""Tests for SecDownloader interface."""

from datetime import date
from pathlib import Path

from backend.datasets.sec_downloader import SecDownloader


def test_download():
    """Test all parameters of SecDownloader download."""
    sec = SecDownloader()
    sec.download("FICO", "8-K", after=date(2024, 3, 24), before=date(2025, 3, 24), limit=5)
    path = Path("backend/src/backend/datasets/data/sec-edgar-filings/FICO/8-K")
    assert path.exists()
    num_filings = sum(1 for item in path.iterdir() if item.is_dir())
    assert num_filings <= 5


test_download()
