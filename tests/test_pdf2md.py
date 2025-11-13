import os
import typer
import pytest

from pdf2md import main


def test_module_exports():
    assert hasattr(main, "pdf_to_markdown")
    assert callable(main.pdf_to_markdown)


def test_nonexistent_file_raises():
    # Non-existent PDF should cause typer.Exit (SystemExit)
    with pytest.raises(typer.Exit):
        main.pdf_to_markdown("this_file_does_not_exist_12345.pdf")


def test_non_pdf_raises(tmp_path):
    # A non-PDF file should also lead to an Exit
    p = tmp_path / "sample.txt"
    p.write_text("hello world")
    with pytest.raises(typer.Exit):
        main.pdf_to_markdown(str(p))
