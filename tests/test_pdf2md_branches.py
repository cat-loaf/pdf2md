import os
from types import SimpleNamespace

import pytest
import typer

from pdf2md import main


def make_fake_reader(texts):
    pages = [SimpleNamespace(extract_text=(lambda t=t: t)) for t in texts]
    return SimpleNamespace(pages=pages)


def test_md_path_and_no_separators(tmp_path, monkeypatch):
    # Create a fake pdf file
    pdf_file = tmp_path / "doc.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%EOF")

    # Fake reader with 2 pages
    fake = make_fake_reader(["p1", "p2"])
    monkeypatch.setattr(main, "PdfReader", lambda path: fake)

    out = tmp_path / "out.md"
    # Run without separators
    main.pdf_to_markdown(str(pdf_file), md_path=str(out), include_separators=False)

    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "p1" in content and "p2" in content
    assert "---" not in content


def test_custom_separator_and_md_path_relative(tmp_path, monkeypatch):
    pdf_file = tmp_path / "doc2.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%EOF")

    fake = make_fake_reader(["a", "b", "c"])
    monkeypatch.setattr(main, "PdfReader", lambda path: fake)

    # change cwd to tmp_path so relative md_path is created there
    monkeypatch.chdir(tmp_path)
    rel_out = "custom.md"
    main.pdf_to_markdown(str(pdf_file), md_path=rel_out, include_separators=True, separator="***")

    content = (tmp_path / rel_out).read_text(encoding="utf-8")
    assert "***" in content
    assert content.count("***") == 2


def test_overwrite_false_raises(tmp_path, monkeypatch):
    pdf_file = tmp_path / "doc3.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%EOF")

    fake = make_fake_reader(["only"])
    monkeypatch.setattr(main, "PdfReader", lambda path: fake)

    out = tmp_path / "exists.md"
    out.write_text("already")

    with pytest.raises(typer.Exit):
        main.pdf_to_markdown(str(pdf_file), md_path=str(out), overwrite=False)


def test_pdfreader_exception_is_caught(tmp_path, monkeypatch):
    pdf_file = tmp_path / "doc4.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%EOF")

    def bad_reader(path):
        raise RuntimeError("boom")

    monkeypatch.setattr(main, "PdfReader", bad_reader)

    with pytest.raises(typer.Exit):
        main.pdf_to_markdown(str(pdf_file))


def test_convert_function_exposes_options(tmp_path, monkeypatch):
    # Ensure convert (the Typer command function) can be called directly with options
    pdf_file = tmp_path / "convert.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%EOF")

    fake = make_fake_reader(["x", "y"])
    monkeypatch.setattr(main, "PdfReader", lambda path: fake)

    out = tmp_path / "from_convert.md"
    # call convert function directly
    main.convert(str(pdf_file), md_path=str(out), include_separators=False, overwrite=True)

    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "x" in content and "y" in content
