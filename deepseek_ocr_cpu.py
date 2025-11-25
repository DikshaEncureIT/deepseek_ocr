"""
DeepSeek-OCR Processing Script (CPU Compatible)
Processes PDF files using DeepSeek-OCR model with Transformers and outputs JSON
"""
import os
import json
import sys
from pathlib import Path
from typing import List, Dict
from PIL import Image
import pdf2image
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoProcessor


class DeepSeekOCRCPU:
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

        # Load model and processor
        self.processor = AutoProcessor.from_pretrained(
            model_name,
            trust_remote_code=True
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            trust_remote_code=True,
            torch_dtype=torch.float32 if self.device == "cpu" else torch.float16,
            device_map=self.device
        )

        self.model.eval()

        print("Model loaded successfully!")

    def process_image(self, image_path: str, prompt: str = "Extract all text from this image.") -> str:
        """
        Process a single image with DeepSeek-OCR

        Args:
            image_path: Path to image file
            prompt: OCR prompt

        Returns:
            Extracted text
        """
        print(f"Processing image: {image_path}")

        # Load image
        image = Image.open(image_path).convert('RGB')

        # Prepare inputs
        inputs = self.processor(
            text=prompt,
            images=image,
            return_tensors="pt"
        ).to(self.device)

        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=8192,
                temperature=0.0,
                do_sample=False,
            )

        # Decode output
        result_text = self.processor.decode(outputs[0], skip_special_tokens=True)

        # Remove prompt from output
        if prompt in result_text:
            result_text = result_text.replace(prompt, "").strip()

        return result_text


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


def process_pdf_with_ocr(pdf_path: str, ocr_model: DeepSeekOCRCPU, temp_folder: str = "temp") -> Dict:
    """
    Process a PDF file with DeepSeek-OCR

    Args:
        pdf_path: Path to PDF file
        ocr_model: DeepSeekOCRCPU instance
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
    ocr_model = DeepSeekOCRCPU(model_name=model_name)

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

    print("DeepSeek-OCR Processing Pipeline (CPU Compatible)")
    print("="*60)

    process_all_pdfs(pdf_folder, output_folder)
