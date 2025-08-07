"""Core conversion logic for PDF to markdown using Google Cloud Vision."""

import pathlib
from collections.abc import Generator

from pdf2image import convert_from_path

from pdf_to_markdown.ocr_engines import get_ocr_engine


def write_page(
    page_num: int,
    img_path: pathlib.Path,
    text: str,
    output_dir: pathlib.Path,
) -> pathlib.Path:
    """Write a markdown file for a single page with OCR text and embedded image.

    Args:
        page_num: The page number (1-indexed)
        img_path: Path to the page image file
        text: OCR-extracted text content
        output_dir: Directory to write the markdown file

    Returns:
        Path to the created markdown file
    """
    md_content = f"""---
page: {page_num}
---

![Page {page_num}]({img_path.name})

{text}
"""
    out_file = output_dir / f"page-{page_num:03d}.md"
    out_file.write_text(md_content, encoding="utf-8")
    return out_file


def convert_pdf_to_markdown(
    pdf_path: pathlib.Path,
    output_dir: pathlib.Path,
    dpi: int = 300,
    thread_count: int = 4,
    verbose: bool = False,
) -> Generator[tuple[int, pathlib.Path], None, None]:
    """Convert a PDF file to a series of markdown files with OCR.

    Args:
        pdf_path: Path to the input PDF file
        output_dir: Directory to save output files
        dpi: DPI for PDF to image conversion (default: 300)
        thread_count: Number of threads for conversion (default: 4)
        verbose: Enable verbose output (default: False)

    Yields:
        Tuple of (page_number, markdown_file_path) for each processed page

    Raises:
        FileNotFoundError: If the PDF file doesn't exist
        ValueError: If output directory cannot be created
        RuntimeError: If Google Cloud Vision is not configured
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    output_dir.mkdir(parents=True, exist_ok=True)

    # Initialize Google Cloud Vision OCR engine
    if verbose:
        print("🤖 Initializing Google Cloud Vision OCR...")
    
    ocr_engine = get_ocr_engine()
    
    if verbose:
        print("✅ Google Cloud Vision ready")

    # Convert PDF to images
    if verbose:
        print(f"📄 Converting PDF to images (DPI: {dpi})...")
    
    pages = convert_from_path(
        pdf_path,
        dpi=dpi,
        fmt="png",
        thread_count=thread_count,
    )

    for i, img in enumerate(pages, start=1):
        img_path = output_dir / f"page-{i:03d}.png"
        img.save(img_path, "PNG")

        # Perform OCR
        if verbose:
            print(f"  🔍 Processing page {i} with Google Vision...")
        
        ocr_text = ocr_engine.extract_text(img_path)

        # Clean up trailing whitespace
        ocr_text = "\n".join(line.rstrip() for line in ocr_text.splitlines())

        # Write markdown file
        md_path = write_page(i, img_path, ocr_text, output_dir)
        yield i, md_path


def process_multiple_pdfs(
    pdf_paths: list[pathlib.Path],
    output_base_dir: pathlib.Path,
    dpi: int = 300,
    thread_count: int = 4,
    verbose: bool = False,
) -> dict[str, list[pathlib.Path]]:
    """Process multiple PDF files into separate output directories.

    Args:
        pdf_paths: List of PDF file paths to process
        output_base_dir: Base directory for output (subdirs created per PDF)
        dpi: DPI for PDF to image conversion
        thread_count: Number of threads for conversion (default: 4)
        verbose: Enable verbose output (default: False)

    Returns:
        Dictionary mapping PDF names to lists of created markdown files

    Raises:
        FileNotFoundError: If any PDF file doesn't exist
        RuntimeError: If Google Cloud Vision is not configured
    """
    results = {}

    for pdf_path in pdf_paths:
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        # Create output directory named after the PDF (without extension)
        pdf_name = pdf_path.stem
        output_dir = output_base_dir / pdf_name
        output_dir.mkdir(parents=True, exist_ok=True)

        # Process the PDF
        markdown_files = []
        for _, md_path in convert_pdf_to_markdown(
            pdf_path, 
            output_dir, 
            dpi=dpi, 
            thread_count=thread_count, 
            verbose=verbose,
        ):
            markdown_files.append(md_path)

        results[pdf_name] = markdown_files

    return results