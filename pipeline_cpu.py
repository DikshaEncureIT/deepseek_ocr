"""
Complete Pipeline: Excel -> PDF -> DeepSeek-OCR -> JSON (CPU Compatible)
"""
import os
import sys
import argparse
from pathlib import Path
from excel_to_pdf import convert_all_excel_in_folder
from deepseek_ocr_cpu import process_all_pdfs


def run_pipeline(input_folder: str = "input", output_folder: str = "output", model_name: str = "deepseek-ai/DeepSeek-OCR"):
    """
    Run the complete pipeline:
    1. Convert Excel files to PDF
    2. Process PDFs with DeepSeek-OCR (CPU compatible)
    3. Generate JSON output

    Args:
        input_folder: Folder containing Excel files
        output_folder: Folder for PDF and JSON output
        model_name: DeepSeek-OCR model name
    """
    print("="*80)
    print("DeepSeek-OCR Pipeline: Excel -> PDF -> OCR -> JSON (CPU Compatible)")
    print("="*80)

    # Create output folder if it doesn't exist
    Path(output_folder).mkdir(parents=True, exist_ok=True)

    # Step 1: Convert Excel to PDF
    print("\n[STEP 1/2] Converting Excel files to PDF...")
    print("-"*80)
    pdf_files = convert_all_excel_in_folder(input_folder, output_folder)

    if not pdf_files:
        print("\n✗ No Excel files found or conversion failed.")
        print(f"  Please place Excel files (.xlsx, .xls) in the '{input_folder}' folder.")
        return False

    print(f"\n✓ Successfully converted {len(pdf_files)} Excel file(s) to PDF")

    # Step 2: Process PDFs with DeepSeek-OCR
    print("\n[STEP 2/2] Processing PDFs with DeepSeek-OCR (CPU mode)...")
    print("-"*80)

    try:
        process_all_pdfs(output_folder, output_folder, model_name)
        print(f"\n✓ Pipeline completed successfully!")
        print(f"  Output files saved in: {output_folder}/")
        return True

    except Exception as e:
        print(f"\n✗ Error during OCR processing: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Process Excel files with DeepSeek-OCR (CPU Compatible)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pipeline_cpu.py
  python pipeline_cpu.py --input-folder my_input --output-folder my_output
  python pipeline_cpu.py --model deepseek-ai/DeepSeek-OCR

Workflow:
  1. Place Excel files (.xlsx, .xls) in the input folder
  2. Run this script
  3. Find PDF files and JSON OCR results in the output folder

Note: This version runs on CPU and will be slower than GPU version.
      For better performance, use pipeline.py on a machine with CUDA-capable GPU.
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
        help='Folder for output files (default: output)'
    )

    parser.add_argument(
        '--model',
        type=str,
        default='deepseek-ai/DeepSeek-OCR',
        help='DeepSeek-OCR model name (default: deepseek-ai/DeepSeek-OCR)'
    )

    args = parser.parse_args()

    # Run pipeline
    success = run_pipeline(
        input_folder=args.input_folder,
        output_folder=args.output_folder,
        model_name=args.model
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
