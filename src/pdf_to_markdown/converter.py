"""Core conversion logic for PDF to markdown using Google Cloud Vision."""

import pathlib
from collections.abc import Generator
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import NamedTuple

from pdf2image import convert_from_path

from pdf_to_markdown.ocr_engines import get_ocr_engine


class OCRResult(NamedTuple):
    """Result from OCR processing."""

    page_num: int
    text: str
    success: bool
    error: str | None = None


def process_page_ocr(page_num: int, img_path: pathlib.Path) -> OCRResult:
    """Process a single page with OCR.

    Args:
        page_num: The page number (1-indexed)
        img_path: Path to the page image file

    Returns:
        OCRResult with page number, extracted text, and success status
    """
    try:
        ocr_engine = get_ocr_engine()

        ocr_text = ocr_engine.extract_text(img_path)
        # Clean up trailing whitespace
        ocr_text = "\n".join(line.rstrip() for line in ocr_text.splitlines())

        return OCRResult(page_num=page_num, text=ocr_text, success=True)

    except Exception as e:
        error_msg = f"OCR failed for page {page_num}: {e}"
        return OCRResult(page_num=page_num, text="", success=False, error=error_msg)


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

    # Phase 1: Convert PDF to images (threaded via pdf2image)
    if verbose:
        print(f"📄 Phase 1: Converting PDF to images (DPI: {dpi}, threads: {thread_count})...")

    pages = convert_from_path(
        pdf_path,
        dpi=dpi,
        fmt="png",
        thread_count=thread_count,
    )

    # Save all images first
    image_paths = []
    for i, img in enumerate(pages, start=1):
        img_path = output_dir / f"page-{i:03d}.png"
        img.save(img_path, "PNG")
        image_paths.append((i, img_path))
        if verbose:
            print(f"  📸 Saved page {i} image: {img_path.name}")

    # Phase 2: Parallel OCR processing
    if verbose:
        print(
            f"🤖 Phase 2: Processing {len(image_paths)} pages with Google Vision (threads: {thread_count})..."
        )

    # Initialize OCR engine once
    get_ocr_engine()  # This will raise an error if not available

    # Process OCR in parallel
    ocr_results = {}
    with ThreadPoolExecutor(max_workers=thread_count) as executor:
        # Submit all OCR tasks
        future_to_page = {
            executor.submit(process_page_ocr, page_num, img_path): page_num
            for page_num, img_path in image_paths
        }

        # Collect results as they complete
        for completed_count, future in enumerate(as_completed(future_to_page), 1):
            result = future.result()
            ocr_results[result.page_num] = result

            if verbose:
                if result.success:
                    print(
                        f"  ✅ OCR completed: page {result.page_num} ({completed_count}/{len(image_paths)})"
                    )
                else:
                    print(
                        f"  ❌ OCR failed: page {result.page_num} ({completed_count}/{len(image_paths)}): {result.error}"
                    )
            elif not result.success:
                print(f"❌ {result.error}")

    # Phase 3: Write markdown files in page order
    if verbose:
        print("📝 Phase 3: Writing markdown files...")

    for page_num, img_path in image_paths:
        result = ocr_results[page_num]
        if result.success:
            md_path = write_page(page_num, img_path, result.text, output_dir)
            yield page_num, md_path
        else:
            # Create markdown with error message
            md_path = write_page(page_num, img_path, f"ERROR: {result.error}", output_dir)
            yield page_num, md_path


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
