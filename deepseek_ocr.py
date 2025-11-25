"""
DeepSeek-OCR Processing Script
Processes PDF files using DeepSeek-OCR model with vLLM and outputs JSON
"""
import os
import json
import sys
from pathlib import Path
from typing import List, Dict
from PIL import Image
import pdf2image
from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor


class DeepSeekOCR:
    
    """DeepSeek-OCR processor for extracting text from images"""

    def __init__(self, model_name: str = "deepseek-ai/DeepSeek-OCR"):
        """
        Initialize DeepSeek-OCR model

        Args:
            model_name: HuggingFace model name
        """
        print(f"Loading DeepSeek-OCR model: {model_name}")
        print("This may take a few minutes on first run...")

        self.llm = LLM(
            model=model_name,
            enable_prefix_caching=False,
            mm_processor_cache_gb=0,
            logits_processors=[NGramPerReqLogitsProcessor],
            trust_remote_code=True,
        )

        self.sampling_params = SamplingParams(
            max_tokens=8192,
            temperature=0.0,
        )

        print("Model loaded successfully!")

    def process_image(self, image_path: str, prompt: str = "<image>\nFree OCR.") -> str:
        """
        Process a single image with DeepSeek-OCR

        Args:
            image_path: Path to image file
            prompt: OCR prompt

        Returns:
            Extracted text
        """
        print(f"Processing image: {image_path}")

        # Prepare input
        inputs = {
            "prompt": prompt,
            "multi_modal_data": {
                "image": Image.open(image_path)
            }
        }

        # Generate
        outputs = self.llm.generate(inputs, sampling_params=self.sampling_params)

        # Extract text from output
        result_text = outputs[0].outputs[0].text

        return result_text

    def process_images_batch(self, image_paths: List[str], prompt: str = "<image>\nFree OCR.") -> List[str]:
        """
        Process multiple images in batch

        Args:
            image_paths: List of image file paths
            prompt: OCR prompt

        Returns:
            List of extracted texts
        """
        print(f"Processing {len(image_paths)} images in batch...")

        # Prepare batched inputs
        inputs = []
        for img_path in image_paths:
            inputs.append({
                "prompt": prompt,
                "multi_modal_data": {
                    "image": Image.open(img_path)
                }
            })

        # Generate for all images
        outputs = self.llm.generate(inputs, sampling_params=self.sampling_params)

        # Extract texts
        results = [output.outputs[0].text for output in outputs]

        return results


def pdf_to_images(pdf_path: str, output_folder: str, dpi: int = 200) -> List[str]:
    """
    Convert PDF pages to images

    Args:
        pdf_path: Path to PDF file
        output_folder: Folder to save images
        dpi: DPI for image conversion

    Returns:
        List of image file paths
    """
    print(f"Converting PDF to images: {pdf_path}")

    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    # Convert PDF to images
    images = pdf2image.convert_from_path(pdf_path, dpi=dpi)

    image_paths = []
    pdf_name = Path(pdf_path).stem

    for i, image in enumerate(images):
        image_filename = f"{pdf_name}_page_{i+1}.png"
        image_path = output_path / image_filename
        image.save(image_path, 'PNG')
        image_paths.append(str(image_path))

    print(f"Created {len(image_paths)} images from PDF")
    return image_paths


def process_pdf_with_ocr(pdf_path: str, ocr_model: DeepSeekOCR, temp_folder: str = "temp") -> Dict:
    """
    Process a PDF file with DeepSeek-OCR

    Args:
        pdf_path: Path to PDF file
        ocr_model: DeepSeekOCR instance
        temp_folder: Temporary folder for intermediate images

    Returns:
        Dictionary with OCR results
    """
    print(f"\n{'='*60}")
    print(f"Processing PDF: {pdf_path}")
    print(f"{'='*60}")

    # Convert PDF to images
    image_paths = pdf_to_images(pdf_path, temp_folder)

    # Process images with OCR
    ocr_results = []

    for i, img_path in enumerate(image_paths):
        try:
            text = ocr_model.process_image(img_path)
            ocr_results.append({
                "page": i + 1,
                "image_path": img_path,
                "text": text
            })
            print(f"Page {i+1} processed successfully")
        except Exception as e:
            print(f"Error processing page {i+1}: {str(e)}")
            ocr_results.append({
                "page": i + 1,
                "image_path": img_path,
                "text": "",
                "error": str(e)
            })

    # Compile results
    result = {
        "source_pdf": pdf_path,
        "total_pages": len(image_paths),
        "pages": ocr_results,
        "full_text": "\n\n".join([page["text"] for page in ocr_results if page.get("text")])
    }

    # Clean up temporary images
    for img_path in image_paths:
        try:
            os.remove(img_path)
        except Exception as e:
            print(f"Warning: Could not delete temporary image {img_path}: {e}")

    return result


def process_all_pdfs(pdf_folder: str, output_folder: str, model_name: str = "deepseek-ai/DeepSeek-OCR"):
    """
    Process all PDF files in a folder

    Args:
        pdf_folder: Folder containing PDF files
        output_folder: Folder for output JSON files
        model_name: DeepSeek-OCR model name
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
    for pdf_file in pdf_files:
        try:
            # Process PDF
            result = process_pdf_with_ocr(str(pdf_file), ocr_model)

            # Save JSON output
            json_filename = pdf_file.stem + "_ocr.json"
            json_path = output_path / json_filename

            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)

            print(f"\n✓ Results saved to: {json_path}")

        except Exception as e:
            print(f"\n✗ Error processing {pdf_file}: {str(e)}")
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
