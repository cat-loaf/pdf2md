# pdf2md

pdf2md is a small command-line tool that extracts text from PDF files and writes the result to a Markdown (.md) file. Pages are separated with a configurable page separator so downstream processors (including LLMs) can easily split content by page.


<img src="./preview.jpeg">

Why this exists
----------------
- This tool is built to help Large Language Models (LLMs) and automated workflows read the important textual content from PDFs without ingesting unnecessary binary data or extra tokens. By converting PDFs to Markdown, you reduce token usage and simplify downstream parsing.

Quick features
--------------
- Simple CLI command: `pdf2md convert <file.pdf>`
- Configurable output path, separator, and overwrite behavior.
- Uses `pypdf` for PDF parsing (lighter-weight, actively maintained replacement for the deprecated PyPDF2).

Install & run (developer-friendly)
---------------------------------
This project uses `uv` as the local runner. To run the CLI or tests through the project's configured environment use `uv run`.

- Run the CLI help:

```bash
uv run pdf2md --help
```

- Convert a PDF to Markdown (example):

```bash
uv run pdf2md convert path/to/document.pdf --md-path out.md --separator "---" --overwrite
```

Testing and coverage
--------------------
- Run tests:

```bash
uv run pytest -q
```

- Run tests with coverage report for the package:

```bash
uv run pytest -- -q --cov=src/pdf2md --cov-report=term-missing
```

Notes about dependencies
------------------------
- The project depends on `pypdf` for PDF parsing. The dev extras include `pytest` and `pytest-cov` for testing and coverage.
- There is a lingering `typer[all]` extra in the project dependencies; it emits a warning because that extra doesn't exist on some `typer` releases. You can remove the `[all]` extra if not needed.

Development notes
-----------------
- Tests are written to avoid generating real PDFs by monkeypatching `PdfReader`. If you want end-to-end tests that generate PDFs, consider adding a dev dependency like `reportlab` and add an integration test that writes a small PDF and runs the conversion.
- The CLI's `convert` command exposes options:
  - `--md-path TEXT` — optional output path for the Markdown file (defaults to `<pdf_basename>.md` in the current working directory)
  - `--include-separators / --no-include-separators` — whether to insert page separators
  - `--separator TEXT` — the page separator string (default `---`)
  - `--overwrite / --no-overwrite` — whether to overwrite an existing output file

Changelog / migration
---------------------
- The project migrated from the deprecated `PyPDF2` package to `pypdf`. See the source and tests for the changes. Consider adding a `CHANGES.md` entry if you track releases.

License
-------
MIT

Self-hosting the web UI
-----------------------
You can run a small web interface that lets you drag-and-drop a PDF, preview the generated Markdown, download it, or copy it to clipboard.

Start the web UI with the project's runner:

```bash
uv run pdf2md host -- --host 0.0.0.0 --port 8000
```

Then open http://127.0.0.1:8000 (or http://<your-host>:8000) in a browser. The UI posts the PDF to `/api/convert` and returns the Markdown text.

Notes:
- The web UI uses the same `pypdf` extraction logic. Uploaded PDFs are written to a temporary file on the server and removed after processing.
- Make sure your environment has `fastapi` and `uvicorn` installed (they are listed in the project dependencies).
