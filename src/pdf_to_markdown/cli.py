"""Command-line interface for PDF to Markdown converter using Google Cloud Vision."""

import argparse
import pathlib
import sys
from typing import NoReturn

from pdf_to_markdown.converter import convert_pdf_to_markdown, process_multiple_pdfs


def parse_args() -> argparse.Namespace:
    """Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Convert PDF files to markdown using Google Cloud Vision OCR",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  Convert a single PDF:
    pdf-to-markdown input.pdf -o output_dir/

  Convert multiple PDFs:
    pdf-to-markdown file1.pdf file2.pdf -o output_dir/

  Convert all PDFs in a directory:
    pdf-to-markdown input_dir/*.pdf -o output_dir/

  Adjust DPI for better OCR quality:
    pdf-to-markdown input.pdf -o output_dir/ --dpi 400""",
    )

    parser.add_argument(
        "pdf_files",
        nargs="+",
        type=pathlib.Path,
        help="PDF file(s) to convert",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=pathlib.Path,
        required=True,
        help="Output directory for markdown files",
    )

    parser.add_argument(
        "--dpi",
        type=int,
        default=300,
        help="DPI for PDF to image conversion (default: 300)",
    )

    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="Number of threads for PDF conversion (default: 4)",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    return parser.parse_args()


def main() -> NoReturn | None:
    """Main entry point for the CLI."""
    args = parse_args()

    # Validate input files exist
    missing_files = [f for f in args.pdf_files if not f.exists()]
    if missing_files:
        print("❌ Error: The following files were not found:", file=sys.stderr)
        for f in missing_files:
            print(f"  - {f}", file=sys.stderr)
        sys.exit(1)

    # Create output directory
    args.output.mkdir(parents=True, exist_ok=True)

    total_files = len(args.pdf_files)

    if total_files == 1:
        # Single file conversion
        pdf_file = args.pdf_files[0]
        if args.verbose:
            print(f"📄 Converting: {pdf_file}")
            print(f"📁 Output directory: {args.output}")
            print(f"🔍 DPI: {args.dpi}")

        try:
            page_count = 0
            for page_num, md_path in convert_pdf_to_markdown(
                pdf_file,
                args.output,
                dpi=args.dpi,
                thread_count=args.threads,
                verbose=args.verbose,
            ):
                page_count = page_num
                if args.verbose:
                    print(f"  ✅ Page {page_num}: {md_path.name}")

            print(f"✨ Successfully converted {page_count} pages to {args.output}")

        except Exception as e:
            print(f"❌ Error converting {pdf_file}: {e}", file=sys.stderr)
            sys.exit(1)

    else:
        # Multiple file conversion
        if args.verbose:
            print(f"📚 Converting {total_files} PDF files")
            print(f"📁 Base output directory: {args.output}")
            print(f"🔍 DPI: {args.dpi}")

        try:
            results = process_multiple_pdfs(
                args.pdf_files,
                args.output,
                dpi=args.dpi,
                thread_count=args.threads,
                verbose=args.verbose,
            )

            # Summary
            print("\n✨ Conversion complete!")
            for pdf_name, md_files in results.items():
                print(f"  📄 {pdf_name}: {len(md_files)} pages → {args.output / pdf_name}/")

        except Exception as e:
            print(f"❌ Error during conversion: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
