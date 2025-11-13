import os
from typing import Optional

from pypdf import PdfReader
import typer
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, PlainTextResponse
import tempfile
import uvicorn
import logging
from pathlib import Path

app = typer.Typer(help="Convert PDFs to Markdown with page separators (---).",
                  add_completion=False)

# FastAPI app for self-hosting a simple UI
web_app = FastAPI(title="pdf2md web")

# configure basic logging for CLI and web app
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("pdf2md")


def pdf_to_markdown(
    pdf_path: str,
    md_path: Optional[str] = None,
    include_separators: bool = True,
    separator: str = "---",
    overwrite: bool = True,
):
    """Extract text from a PDF and save it as a Markdown file.

    Parameters
    - pdf_path: Path to the input PDF.
    - md_path: Optional output path for the Markdown file. If None, uses the PDF base name.
    - include_separators: Whether to insert page separators between pages.
    - separator: The page separator string (default '---').
    - overwrite: Whether to overwrite an existing output file.
    """
    pdf_path = os.path.abspath(pdf_path)

    if not os.path.isfile(pdf_path):
        typer.echo(f"❌ Error: File '{pdf_path}' not found.")
        raise typer.Exit(code=1)

    if not pdf_path.lower().endswith(".pdf"):
        typer.echo("❌ Error: Input file must be a PDF.")
        raise typer.Exit(code=1)

    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    if md_path:
        md_path = os.path.abspath(md_path)
    else:
        md_path = os.path.join(os.getcwd(), base_name + ".md")

    if os.path.exists(md_path) and not overwrite:
        typer.echo(f"❌ Error: Output file '{md_path}' already exists (overwrite=False).")
        raise typer.Exit(code=1)

    try:
        reader = PdfReader(pdf_path)
        text_pages = []

        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text_pages.append(text.strip())
            typer.echo(f"📖 Extracted page {i}/{len(reader.pages)}")

        if include_separators:
            md_content = ("\n\n" + separator + "\n\n").join(text_pages)
        else:
            md_content = "\n\n".join(text_pages)

        with open(md_path, "w", encoding="utf-8") as md_file:
            md_file.write(md_content)

        typer.echo(f"✅ Successfully saved text to '{md_path}'")

    except Exception as e:
        typer.echo(f"❌ Error processing PDF: {e}")
        raise typer.Exit(code=1)


@web_app.get("/", response_class=HTMLResponse)
def home():
    """Return a simple drag-and-drop UI for uploading PDFs.

    The HTML is stored in `src/pdf2md/templates/index.html` to keep the module
    source small and easier to maintain.
    """
    tpl_path = Path(__file__).parent / "templates" / "index.html"
    try:
        return HTMLResponse(tpl_path.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.exception("Failed to load UI template: %s", exc)
        return HTMLResponse("<h1>Internal error</h1>", status_code=500)


@web_app.post('/api/convert', response_class=PlainTextResponse)
async def api_convert(
    file: UploadFile = File(...),
    separator: str = Form('---'),
    include_separators: bool = Form(True),
):
    """Accept an uploaded PDF and return Markdown text."""
    filename = (getattr(file, 'filename', '') or '').lower()
    if not filename.endswith('.pdf'):
        return PlainTextResponse('Input must be a PDF', status_code=400)

    # write to a temporary file and use PdfReader to extract text
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        data = await file.read()
        tmp.write(data)
        tmp_path = tmp.name

    try:
        reader = PdfReader(tmp_path)
        text_pages = []
        for page in reader.pages:
            text_pages.append((page.extract_text() or "").strip())

        if include_separators:
            md_content = ("\n\n" + separator + "\n\n").join(text_pages)
        else:
            md_content = "\n\n".join(text_pages)

        return PlainTextResponse(md_content)
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass
    

@app.command()
def convert(
    pdf_path: str,
    md_path: Optional[str] = typer.Option(
        None, help="Optional path for the output markdown file (defaults to <pdf_basename>.md)"
    ),
    include_separators: bool = typer.Option(
        True, help="Insert page separators between pages"
    ),
    separator: str = typer.Option("---", help="Page separator string"),
    overwrite: bool = typer.Option(True, help="Overwrite existing output file if present"),
):
    """Convert a PDF file to a Markdown (.md) file with page separators.

    The Typer command exposes options for output path, separators, and overwrite behavior.
    """
    pdf_to_markdown(
        pdf_path,
        md_path=md_path,
        include_separators=include_separators,
        separator=separator,
        overwrite=overwrite,
    )


@app.command()
def host(host: str = typer.Option('127.0.0.1', help='Host to bind the web UI'), port: int = typer.Option(8000, help='Port to serve the web UI')):
    """Host a simple web UI (FastAPI) for uploading PDFs and downloading Markdown."""
    typer.echo(f"🌐 Starting pdf2md web UI at http://{host}:{port}")
    # Run uvicorn programmatically
    uvicorn.run(web_app, host=host, port=port)


if __name__ == "__main__":
    app()
