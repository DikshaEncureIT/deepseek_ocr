"""
DeepSeek-OCR Processing Script (CPU Compatible)
Processes PDF files using DeepSeek-OCR model with Transformers and outputs structured JSON
"""
import os
import json
import sys
from pathlib import Path
from typing import List, Dict
from PIL import Image
import pdf2image
import torch
from transformers import AutoTokenizer, AutoModel
import pandas as pd


class DeepSeekOCR:

    """DeepSeek-OCR processor for extracting text from images (CPU compatible)"""

    def __init__(self, model_name: str = "deepseek-ai/DeepSeek-OCR"):
        """
        Initialize DeepSeek-OCR model

        Args:
            model_name: HuggingFace model name
        """
        print(f"Loading DeepSeek-OCR model: {model_name}")
        print("This may take a few minutes on first run...")

        # Determine device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {self.device}")

        if self.device == "cpu":
            print("WARNING: Running on CPU will be slow. Consider using a GPU for better performance.")

        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True
        )

        # Load model with appropriate settings based on device
        if self.device == "cuda":
            # Use flash attention for GPU
            self.model = AutoModel.from_pretrained(
                model_name,
                _attn_implementation='flash_attention_2',
                trust_remote_code=True,
                use_safetensors=True
            )
            self.model = self.model.eval().cuda().to(torch.bfloat16)
        else:
            # Use eager attention for CPU
            self.model = AutoModel.from_pretrained(
                model_name,
                _attn_implementation='eager',
                trust_remote_code=True,
                use_safetensors=True
            )
            self.model = self.model.eval()

        print("Model loaded successfully!")

    def process_image(self, image_path: str, prompt: str = None,
                     base_size: int = 1536, image_size: int = 1024,
                     extract_tables: bool = True) -> Dict:
        """
        Process an image with DeepSeek-OCR for structured data extraction

        Args:
            image_path: Path to image file
            prompt: OCR prompt instruction (if None, uses optimized default)
            base_size: Base size for image processing (higher = better quality)
            image_size: Image size parameter (higher = better accuracy)
            extract_tables: Whether to extract structured table data

        Returns:
            Dictionary with extracted text and structured data
        """
        try:
            # Use optimized prompt for table/structured data extraction
            if prompt is None:
                if extract_tables:
                    prompt = (
                        "<image>\n<|grounding|>"
                        "Extract all text and tables from this document. "
                        "Preserve the table structure with headers and rows. "
                        "Convert to markdown format with proper table formatting. "
                        "Include all numerical data, dates, and text exactly as shown."
                    )
                else:
                    prompt = "<image>\n<|grounding|>Convert the document to markdown with high accuracy."

            print(f"  Processing with prompt: {prompt[:80]}...")

            # Use the model's infer method with optimized parameters
            result = self.model.infer(
                self.tokenizer,
                prompt=prompt,
                image_file=image_path,
                output_path=None,
                base_size=base_size,
                image_size=image_size,
                crop_mode=True,
                save_results=False,
                test_compress=False
            )

            # Extract and structure the result
            extracted_data = {
                'raw_text': '',
                'markdown': '',
                'has_tables': False,
                'extraction_successful': False
            }

            if isinstance(result, dict) and 'text' in result:
                extracted_data['raw_text'] = result['text']
                extracted_data['markdown'] = result['text']
                extracted_data['extraction_successful'] = True
            elif isinstance(result, str):
                extracted_data['raw_text'] = result
                extracted_data['markdown'] = result
                extracted_data['extraction_successful'] = True
            else:
                extracted_data['raw_text'] = str(result)
                extracted_data['markdown'] = str(result)
                extracted_data['extraction_successful'] = bool(result)

            # Check if tables were detected in the markdown
            if '|' in extracted_data['markdown'] and '---' in extracted_data['markdown']:
                extracted_data['has_tables'] = True

            return extracted_data

        except Exception as e:
            print(f"Error during OCR processing: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'raw_text': '',
                'markdown': '',
                'has_tables': False,
                'extraction_successful': False,
                'error': str(e)
            }



def pdf_to_images(pdf_path: str, output_folder: str, dpi: int = 300) -> List[str]:
    """
    Convert PDF pages to images with high quality for OCR

    Args:
        pdf_path: Path to PDF file
        output_folder: Folder to save images
        dpi: DPI for image conversion (higher = better OCR accuracy)

    Returns:
        List of image file paths
    """
    print(f"Converting PDF to images: {pdf_path}")
    print(f"  Using DPI: {dpi} (higher DPI = better OCR accuracy)")

    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    # Convert PDF to images with high quality
    images = pdf2image.convert_from_path(pdf_path, dpi=dpi, fmt='png')

    image_paths = []
    pdf_name = Path(pdf_path).stem

    for i, image in enumerate(images):
        image_filename = f"{pdf_name}_page_{i+1}.png"
        image_path = output_path / image_filename
        # Save with high quality
        image.save(image_path, 'PNG', optimize=False, quality=100)
        image_paths.append(str(image_path))
        print(f"  Created image {i+1}/{len(images)}: {image_filename}")

    print(f"Created {len(image_paths)} images from PDF")
    return image_paths


def process_pdf_with_ocr(pdf_path: str, ocr_model: DeepSeekOCR, temp_folder: str = "temp",
                         pdf_metadata: Dict = None, dpi: int = 300) -> Dict:
    """
    Process a PDF file with DeepSeek-OCR for structured data extraction

    Args:
        pdf_path: Path to PDF file
        ocr_model: DeepSeekOCR instance
        temp_folder: Temporary folder for intermediate images
        pdf_metadata: Optional metadata from Excel conversion
        dpi: DPI for image conversion (higher = better accuracy)

    Returns:
        Dictionary with structured OCR results and metadata
    """
    print(f"\n{'='*60}")
    print(f"Processing PDF: {pdf_path}")
    print(f"{'='*60}")

    # Convert PDF to images with high DPI
    image_paths = pdf_to_images(pdf_path, temp_folder, dpi=dpi)

    # Process images with OCR
    ocr_results = []
    all_markdown = []
    has_tables = False

    for i, img_path in enumerate(image_paths):
        print(f"\nProcessing page {i+1}/{len(image_paths)}...")
        try:
            # Extract structured data
            extracted_data = ocr_model.process_image(img_path, extract_tables=True)

            page_result = {
                "page": i + 1,
                "image_path": img_path,
                "text": extracted_data.get('raw_text', ''),
                "markdown": extracted_data.get('markdown', ''),
                "has_tables": extracted_data.get('has_tables', False),
                "extraction_successful": extracted_data.get('extraction_successful', False)
            }

            if extracted_data.get('has_tables'):
                has_tables = True

            if 'error' in extracted_data:
                page_result['error'] = extracted_data['error']

            ocr_results.append(page_result)

            if extracted_data.get('markdown'):
                all_markdown.append(f"## Page {i+1}\n\n{extracted_data['markdown']}")

            print(f"  ✓ Page {i+1} processed successfully")
            print(f"    - Text extracted: {len(extracted_data.get('raw_text', ''))} characters")
            print(f"    - Tables detected: {'Yes' if extracted_data.get('has_tables') else 'No'}")

        except Exception as e:
            print(f"  ✗ Error processing page {i+1}: {str(e)}")
            import traceback
            traceback.print_exc()
            ocr_results.append({
                "page": i + 1,
                "image_path": img_path,
                "text": "",
                "markdown": "",
                "has_tables": False,
                "extraction_successful": False,
                "error": str(e)
            })

    # Compile comprehensive results
    result = {
        "source_pdf": pdf_path,
        "source_excel": pdf_metadata.get('source_excel') if pdf_metadata else None,
        "total_pages": len(image_paths),
        "processing_date": pd.Timestamp.now().isoformat(),
        "ocr_settings": {
            "dpi": dpi,
            "model": "deepseek-ai/DeepSeek-OCR",
            "extract_tables": True
        },
        "pages": ocr_results,
        "full_text": "\n\n".join([page.get("text", "") for page in ocr_results if page.get("text")]),
        "full_markdown": "\n\n".join(all_markdown),
        "has_tables": has_tables,
        "successful_pages": sum(1 for page in ocr_results if page.get("extraction_successful")),
        "failed_pages": sum(1 for page in ocr_results if not page.get("extraction_successful"))
    }

    # Add Excel metadata if available
    if pdf_metadata and 'sheets' in pdf_metadata:
        result['excel_sheets'] = pdf_metadata['sheets']

    # Clean up temporary images
    print("\nCleaning up temporary images...")
    for img_path in image_paths:
        try:
            os.remove(img_path)
        except Exception as e:
            print(f"Warning: Could not delete temporary image {img_path}: {e}")

    return result


def process_all_pdfs(pdf_folder: str, output_folder: str, model_name: str = "deepseek-ai/DeepSeek-OCR",
                     pdf_metadata: Dict = None, dpi: int = 300):
    """
    Process all PDF files in a folder with structured data extraction

    Args:
        pdf_folder: Folder containing PDF files
        output_folder: Folder for output JSON files
        model_name: DeepSeek-OCR model name
        pdf_metadata: Optional metadata dictionary from Excel conversion
        dpi: DPI for image conversion (higher = better accuracy)
    """
    pdf_path = Path(pdf_folder)
    output_path = Path(output_folder)

    # Find all PDFs
    pdf_files = list(pdf_path.glob("*.pdf"))

    if not pdf_files:
        print(f"No PDF files found in {pdf_folder}")
        return

    print(f"\nFound {len(pdf_files)} PDF file(s) to process")

    # Initialize OCR model once
    ocr_model = DeepSeekOCR(model_name=model_name)

    # Process each PDF
    for pdf_idx, pdf_file in enumerate(pdf_files, 1):
        try:
            print(f"\n{'='*60}")
            print(f"Processing PDF {pdf_idx}/{len(pdf_files)}: {pdf_file.name}")
            print(f"{'='*60}")

            # Get metadata for this PDF if available
            file_metadata = None
            if pdf_metadata:
                file_metadata = pdf_metadata.get(str(pdf_file))

            # Process PDF with structured extraction
            result = process_pdf_with_ocr(
                str(pdf_file),
                ocr_model,
                temp_folder="temp",
                pdf_metadata=file_metadata,
                dpi=dpi
            )

            # Save JSON output
            json_filename = pdf_file.stem + "_ocr.json"
            json_path = output_path / json_filename

            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)

            print(f"\n{'='*60}")
            print(f"✓ Results saved to: {json_path}")
            print(f"  - Total pages: {result['total_pages']}")
            print(f"  - Successful pages: {result['successful_pages']}")
            print(f"  - Failed pages: {result['failed_pages']}")
            print(f"  - Tables detected: {'Yes' if result['has_tables'] else 'No'}")
            print(f"  - Total text extracted: {len(result['full_text'])} characters")
            print(f"{'='*60}")

        except Exception as e:
            print(f"\n✗ Error processing {pdf_file}: {str(e)}")
            import traceback
            traceback.print_exc()
            continue

    print(f"\n{'='*60}")
    print("Processing complete!")
    print(f"{'='*60}")


if __name__ == "__main__":
    # Default folders
    pdf_folder = "output"
    output_folder = "output"

    # Allow command line arguments
    if len(sys.argv) > 1:
        pdf_folder = sys.argv[1]
    if len(sys.argv) > 2:
        output_folder = sys.argv[2]

    print("DeepSeek-OCR Processing Pipeline")
    print("="*60)

    process_all_pdfs(pdf_folder, output_folder)
