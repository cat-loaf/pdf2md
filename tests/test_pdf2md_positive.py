import os
from types import SimpleNamespace

import pytest

from pdf2md import main


def test_pdf_to_markdown_writes_md(tmp_path, monkeypatch):
    """Simulate a PDF with two pages using monkeypatch and assert markdown output."""
    # Create a fake pdf path (file must exist and end with .pdf)
    pdf_file = tmp_path / "sample.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%EOF")

    # Prepare fake pages that mimic pypdf Page objects
    pages = [SimpleNamespace(extract_text=lambda: "First page text"),
             SimpleNamespace(extract_text=lambda: "Second page text")]

    fake_reader = SimpleNamespace(pages=pages)

    # Ensure the md is written inside tmp_path
    monkeypatch.chdir(tmp_path)

    # Monkeypatch the PdfReader used in the module to return our fake reader
    monkeypatch.setattr(main, "PdfReader", lambda path: fake_reader)

    # Run conversion
    main.pdf_to_markdown(str(pdf_file))

    md_path = tmp_path / "sample.md"
    assert md_path.exists(), "Markdown output file was not created"

    content = md_path.read_text(encoding="utf-8")
    assert "First page text" in content
    assert "Second page text" in content
    # page separator check
    assert "---" in content
