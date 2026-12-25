# PythonScripts

Personal collection of Python utilities for document conversion and Office file media compression.

## Utilities

### PDF to Word

[convert/print-pdf-to-word.py](convert/print-pdf-to-word.py) renders each PDF page as an image and inserts it into a Word document. The resulting `.docx` is a page-image document rather than editable text.

- Convert one PDF:

  ```powershell
  python convert/print-pdf-to-word.py -f "C:\path\to\input.pdf"
  ```

- Convert all PDF files immediately inside a directory:

  ```powershell
  python convert/print-pdf-to-word.py -f "C:\path\to\pdf-directory" --dir
  ```

For one-file mode, the output replaces the input suffix with `.docx` (for example, `input.pdf` becomes `input.docx`). Directory mode uses the same naming rule for each PDF.

### Office media compressor

[compress/compress-office-x.py](compress/compress-office-x.py) extracts a `.docx` or `.pptx` package, compresses embedded media, and repacks the Office file. Image compression is supported through Pillow; embedded video compression requires FFmpeg.

```powershell
python compress/compress-office-x.py -f "C:\path\to\document.docx"
```

The default output is placed next to the input and uses a `.compressed` suffix, for example `document.compressed.docx`.

The script also contains functions for custom image quality, maximum image dimensions, optional video compression, and XML metadata cleanup. The command-line entry point currently uses the basic image-compression workflow.

## Requirements

- Python 3.13 or later
- Python packages listed in [pyproject.toml](pyproject.toml) or [requirements.txt](requirements.txt)
- FFmpeg on `PATH` when embedded Office videos need compression

The project is configured for [uv](https://docs.astral.sh/uv/) and may also be installed with standard Python tooling.

## Setup

Using uv:

```powershell
uv sync
```

Using a virtual environment and pip:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run utilities through the project environment, for example:

```powershell
uv run python convert/print-pdf-to-word.py --help
uv run python compress/compress-office-x.py --help
```

## Project package

[src/pythonscripts/**init**.py](src/pythonscripts/__init__.py) defines the `pythonscripts` console entry point as a placeholder. At present, running `pythonscripts` prints `Hello from pythonscripts!`; the document utilities are invoked as standalone scripts.

## Notes

- PDF conversion uses a fixed page width of 16 cm and screenshot-style page rendering; source text may not remain searchable or editable.
- Office compression supports `.docx` and `.pptx` inputs in the implementation.
- Some Office media formats may be converted or replaced during compression; inspect the output before using it for production documents.
- Generated and temporary files in [tmp/](tmp/) are ignored by Git in the repository configuration.
