"""
Complete Pipeline: Excel -> PDF -> DeepSeek-OCR -> JSON
Optimized for high-accuracy structured data extraction
"""
import os
import sys
import argparse
import time
from pathlib import Path
from datetime import datetime
from excel_to_pdf import convert_all_excel_in_folder
from deepseek_ocr import process_all_pdfs


def run_pipeline(input_folder: str = "input", output_folder: str = "output",
                model_name: str = "deepseek-ai/DeepSeek-OCR",
                dpi: int = 300, optimize_for_ocr: bool = True):
    """
    Run the complete high-accuracy pipeline:
    1. Convert Excel files to OCR-optimized PDF
    2. Process PDFs with DeepSeek-OCR
    3. Generate structured JSON output with tables and metadata

    Args:
        input_folder: Folder containing Excel files
        output_folder: Folder for PDF and JSON output
        model_name: DeepSeek-OCR model name
        dpi: DPI for PDF to image conversion (higher = better accuracy, 300 recommended)
        optimize_for_ocr: Whether to optimize PDF for OCR (larger fonts, better spacing)
    """
    start_time = time.time()

    print("="*80)
    print("DeepSeek-OCR High-Accuracy Pipeline")
    print("Excel → PDF → OCR → Structured JSON")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Input folder: {input_folder}")
    print(f"Output folder: {output_folder}")
    print(f"DPI setting: {dpi} (higher = better accuracy)")
    print(f"OCR optimization: {'Enabled' if optimize_for_ocr else 'Disabled'}")
    print("="*80)

    # Create folders if they don't exist
    Path(input_folder).mkdir(parents=True, exist_ok=True)
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    Path("temp").mkdir(parents=True, exist_ok=True)

    # Step 1: Convert Excel to PDF with OCR optimization
    print("\n" + "="*80)
    print("[STEP 1/2] Converting Excel files to OCR-optimized PDF")
    print("="*80)

    step1_start = time.time()
    result = convert_all_excel_in_folder(input_folder, output_folder, optimize_for_ocr=optimize_for_ocr)

    if not result['pdf_files']:
        print("\n" + "="*80)
        print("✗ No Excel files found or conversion failed.")
        print(f"  Please place Excel files (.xlsx, .xls, .xlsm) in the '{input_folder}' folder.")
        print("="*80)
        return False

    step1_duration = time.time() - step1_start
    print(f"\n✓ Step 1 completed in {step1_duration:.2f} seconds")
    print(f"  Converted {len(result['pdf_files'])} Excel file(s) to PDF")

    # Step 2: Process PDFs with DeepSeek-OCR
    print("\n" + "="*80)
    print("[STEP 2/2] Processing PDFs with DeepSeek-OCR")
    print("="*80)
    print("This step may take several minutes depending on:")
    print("  - Number of pages in the PDFs")
    print("  - DPI setting (higher DPI = slower but more accurate)")
    print("  - Whether using CPU or GPU")
    print("-"*80)

    step2_start = time.time()

    try:
        process_all_pdfs(
            output_folder,
            output_folder,
            model_name,
            pdf_metadata=result['metadata'],
            dpi=dpi
        )

        step2_duration = time.time() - step2_start
        total_duration = time.time() - start_time

        print("\n" + "="*80)
        print("✓ Pipeline completed successfully!")
        print("="*80)
        print(f"Step 1 (Excel → PDF): {step1_duration:.2f} seconds")
        print(f"Step 2 (PDF → JSON): {step2_duration:.2f} seconds")
        print(f"Total time: {total_duration:.2f} seconds")
        print(f"\nOutput location: {output_folder}/")
        print(f"  - PDF files: *. pdf")
        print(f"  - JSON results: *_ocr.json")
        print("\nJSON structure includes:")
        print("  - Full text extraction")
        print("  - Markdown formatted content with tables")
        print("  - Page-by-page results")
        print("  - Excel sheet metadata")
        print("  - Processing statistics")
        print("="*80)

        return True

    except Exception as e:
        print(f"\n✗ Error during OCR processing: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(
        description="High-Accuracy Excel to JSON Pipeline with DeepSeek-OCR",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage (recommended defaults)
  python pipeline.py

  # Custom folders
  python pipeline.py --input-folder my_input --output-folder my_output

  # High-quality mode (slower but more accurate)
  python pipeline.py --dpi 400

  # Standard quality mode (faster)
  python pipeline.py --dpi 200 --no-optimize

Workflow:
  1. Place Excel files (.xlsx, .xls, .xlsm) in the input folder
  2. Run this script
  3. Excel files are converted to OCR-optimized PDFs
  4. PDFs are processed with DeepSeek-OCR for structured data extraction
  5. Results saved as JSON files with tables, metadata, and markdown

Output JSON includes:
  - Full text extraction
  - Markdown formatted content with tables
  - Page-by-page results with extraction status
  - Original Excel sheet metadata
  - Processing statistics and timestamps

Tips for better accuracy:
  - Use higher DPI (300-400) for complex tables
  - Enable OCR optimization (default) for better font rendering
  - Ensure Excel files have clear, well-formatted tables
        """
    )

    parser.add_argument(
        '--input-folder',
        type=str,
        default='input',
        help='Folder containing Excel files (default: input)'
    )

    parser.add_argument(
        '--output-folder',
        type=str,
        default='output',
        help='Folder for output PDF and JSON files (default: output)'
    )

    parser.add_argument(
        '--model',
        type=str,
        default='deepseek-ai/DeepSeek-OCR',
        help='DeepSeek-OCR model name (default: deepseek-ai/DeepSeek-OCR)'
    )

    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='DPI for PDF to image conversion (default: 300, range: 150-600, higher = better accuracy but slower)'
    )

    parser.add_argument(
        '--no-optimize',
        action='store_true',
        help='Disable PDF optimization for OCR (not recommended)'
    )

    args = parser.parse_args()

    # Run pipeline
    success = run_pipeline(
        input_folder=args.input_folder,
        output_folder=args.output_folder,
        model_name=args.model,
        dpi=args.dpi,
        optimize_for_ocr=not args.no_optimize
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
