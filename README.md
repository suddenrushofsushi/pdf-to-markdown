# PDF to Markdown Converter

Convert PDF files to markdown using Google Cloud Vision OCR for excellent handwriting and text recognition.

## Features

- 📄 Convert single or multiple PDF files to markdown
- 🔍 Professional-grade OCR using Google Cloud Vision API
- 🖊️ Excellent handwriting and text recognition
- 🖼️ Preserve original page images alongside extracted text  
- 📁 Organized output with one markdown file per page
- 🚀 Multi-threaded processing for faster conversion
- 💻 Modern Python package using `uv` for dependency management

## System Requirements

- Python 3.12 or higher
- Google Cloud account with billing enabled
- Poppler (for PDF to image conversion)

### Installing System Dependencies

#### macOS
```bash
brew install poppler
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

#### Windows
Download and install:
- [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases/) - Add to PATH after installation

## Installation

### 1. Install uv (if you haven't already)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone and install
```bash
git clone https://github.com/yourusername/pdf-to-markdown.git
cd pdf-to-markdown
uv sync
```

### 3. Set up Google Cloud Vision

1. **Create a Google Cloud Project**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one
   - Enable billing for the project

2. **Enable the Vision API**:
   - Go to [Vision API page](https://console.cloud.google.com/apis/library/vision.googleapis.com)
   - Click "Enable"

3. **Create a Service Account**:
   - Go to [IAM & Admin > Service Accounts](https://console.cloud.google.com/iam-admin/serviceaccounts)
   - Click "Create Service Account"
   - Give it the "Cloud Vision API User" role
   - Create and download a JSON key

4. **Configure credentials**:
   Create a `.env` file in the project root:
   ```bash
   GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/service-account-key.json"
   ```

## Usage

### Command Line Interface

```bash
# Convert a single PDF
uv run pdf-to-markdown input.pdf -o output_dir/

# Convert multiple PDFs
uv run pdf-to-markdown file1.pdf file2.pdf file3.pdf -o output_dir/

# Convert all PDFs in a directory
uv run pdf-to-markdown ~/Documents/PDFs/*.pdf -o ~/Documents/Markdown/

# Adjust DPI for better OCR quality (default is 300)
uv run pdf-to-markdown input.pdf -o output_dir/ --dpi 400

# Enable verbose output
uv run pdf-to-markdown input.pdf -o output_dir/ -v
```

### Python API

You can also use the converter programmatically:

```python
from pathlib import Path
from pdf_to_markdown.converter import convert_pdf_to_markdown

# Convert a single PDF
pdf_path = Path("input.pdf")
output_dir = Path("output_dir")

for page_num, md_path in convert_pdf_to_markdown(pdf_path, output_dir):
    print(f"Converted page {page_num} to {md_path}")
```

## Output Structure

The converter creates the following structure:

```
output_dir/
├── page-001.png       # Image of page 1
├── page-001.md        # Markdown with OCR text and embedded image
├── page-002.png       # Image of page 2
├── page-002.md        # Markdown with OCR text and embedded image
└── ...
```

When converting multiple PDFs, each PDF gets its own subdirectory:

```
output_dir/
├── document1/
│   ├── page-001.png
│   ├── page-001.md
│   └── ...
├── document2/
│   ├── page-001.png
│   ├── page-001.md
│   └── ...
└── ...
```

## Markdown Format

Each markdown file contains:
- YAML frontmatter with page number
- Embedded image of the original page
- OCR-extracted text content

Example:
```markdown
---
page: 1
---

![Page 1](page-001.png)

[OCR extracted text appears here]
```

## Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/pdf-to-markdown.git
cd pdf-to-markdown

# Install with dev dependencies
uv sync --dev

# Run tests
uv run pytest

# Run linting
uv run ruff check .

# Format code
uv run ruff format .
```

### Project Structure

```
pdf-to-markdown/
├── src/
│   └── pdf_to_markdown/
│       ├── __init__.py
│       ├── cli.py           # Command-line interface
│       ├── converter.py     # Core conversion logic
│       └── ocr_engines.py   # Google Cloud Vision OCR
├── tests/                   # Test files
├── examples/                # Example files
├── .env                     # Environment variables (create this)
├── pyproject.toml          # Project configuration
├── README.md
└── .gitignore
```

## Troubleshooting

### OCR Quality Issues
- Increase DPI: Use `--dpi 400` or higher for better text recognition
- Ensure PDFs are not password-protected
- Google Cloud Vision works excellently with both handwritten and printed text

### Google Cloud Issues
- **Billing Error**: Enable billing on your Google Cloud project
- **API Not Enabled**: Enable the Cloud Vision API in the Google Cloud Console
- **Credentials Error**: Ensure your `.env` file points to a valid service account JSON file
- **Permissions Error**: Make sure your service account has the "Cloud Vision API User" role

### Performance
- Adjust thread count with `--threads` flag (default: 4)
- Processing time depends on PDF size, page count, and image complexity
- High DPI values increase processing time but improve OCR accuracy

## Costs

Google Cloud Vision API pricing (as of 2024):
- First 1,000 requests per month: FREE
- Additional requests: $1.50 per 1,000 requests
- See [Google Cloud Vision Pricing](https://cloud.google.com/vision/pricing) for current rates

For typical handwritten notes, costs are very reasonable - usually under $1/month for personal use.

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- [Google Cloud Vision API](https://cloud.google.com/vision) for professional-grade OCR
- Built with [pdf2image](https://github.com/Belval/pdf2image) for PDF processing
- Package management by [uv](https://github.com/astral-sh/uv)