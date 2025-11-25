# DeepSeek-OCR Offline Pipeline

Complete pipeline to convert Excel files to PDF, process them with DeepSeek-OCR offline, and generate JSON output.

## Workflow

```
Excel Files (input/) → PDF Conversion → DeepSeek-OCR Processing → JSON Output (output/)
```

## Prerequisites

- Python 3.8 or higher
- CUDA-compatible GPU (recommended for faster processing)
- Sufficient disk space for model download (~10GB)

## Installation

### 1. Install System Dependencies

For PDF conversion, you'll need poppler-utils:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

**Windows:**
Download and install poppler from: https://github.com/oschwartz10612/poppler-windows/releases/

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Python Dependencies

#### Option A: Using pip (Recommended)
```bash
# Install basic dependencies
pip install openpyxl pandas Pillow reportlab pdf2image

# Install vLLM with CUDA support (choose one method below)

# Method 1: Latest stable vLLM
pip install vllm

# Method 2: Nightly build with CUDA 12.9 (if you have compatible CUDA)
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly --extra-index-url https://download.pytorch.org/whl/cu129

# Method 3: Using requirements file
pip install -r requirements.txt
```

#### Option B: Using uv (faster)
```bash
# Install uv first
pip install uv

# Install dependencies
uv pip install openpyxl pandas Pillow reportlab pdf2image
uv pip install vllm
```

## Project Structure

```
deepseekocr/
├── input/              # Place your Excel files here
├── output/             # PDF and JSON outputs will be saved here
├── temp/               # Temporary image files (auto-created)
├── excel_to_pdf.py     # Excel to PDF converter
├── deepseek_ocr.py     # DeepSeek-OCR processor
├── pipeline.py         # Main pipeline script
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Usage

### Quick Start

1. Place your Excel files in the `input/` folder
2. Run the pipeline:
   ```bash
   python pipeline.py
   ```
3. Find results in the `output/` folder:
   - `*.pdf` - Converted PDF files
   - `*_ocr.json` - OCR results in JSON format

### Advanced Usage

#### Custom folders:
```bash
python pipeline.py --input-folder my_excel_files --output-folder my_results
```

#### Using different model:
```bash
python pipeline.py --model deepseek-ai/DeepSeek-OCR
```

#### Run individual steps:

**Convert Excel to PDF only:**
```bash
python excel_to_pdf.py input output
```

**Process existing PDFs with OCR:**
```bash
python deepseek_ocr.py output output
```

## Output Format

The JSON output contains:

```json
{
  "source_pdf": "path/to/file.pdf",
  "total_pages": 3,
  "pages": [
    {
      "page": 1,
      "image_path": "temp/file_page_1.png",
      "text": "Extracted text from page 1..."
    },
    {
      "page": 2,
      "image_path": "temp/file_page_2.png",
      "text": "Extracted text from page 2..."
    }
  ],
  "full_text": "Combined text from all pages..."
}
```

## GPU Support

For optimal performance, ensure CUDA is available:

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

If CUDA is not available, the model will run on CPU (slower).

## Troubleshooting

### PDF Conversion Issues
- **Error:** `pdf2image.exceptions.PDFInfoNotInstalledError`
  - **Solution:** Install poppler-utils (see Installation step 1)

### Model Loading Issues
- **Error:** Model download fails or is slow
  - **Solution:** Set HuggingFace cache directory:
    ```bash
    export HF_HOME=/path/to/cache
    ```

### Memory Issues
- **Error:** CUDA out of memory
  - **Solution:** Process fewer pages at once or use a machine with more GPU memory

### vLLM Installation Issues
- **Error:** Cannot install vLLM
  - **Solution:** Ensure you have CUDA 12.9 or compatible version installed
  - Try installing without CUDA:
    ```bash
    pip install vllm
    ```

## Configuration

Edit the scripts to customize:

- **PDF DPI:** Change `dpi=200` in `deepseek_ocr.py` (higher = better quality, slower)
- **OCR prompt:** Modify `prompt="<image>\nFree OCR."` for different extraction modes
- **Max tokens:** Adjust `max_tokens=8192` in `deepseek_ocr.py`

## Performance Tips

1. Use GPU for faster processing
2. Process multiple PDFs in batch
3. Adjust DPI based on document quality needs
4. Use SSD for faster I/O operations

## References

- [DeepSeek-OCR Documentation](https://docs.vllm.ai/projects/recipes/en/latest/DeepSeek/DeepSeek-OCR.html)
- [vLLM Documentation](https://docs.vllm.ai/)
- [DeepSeek-OCR on HuggingFace](https://huggingface.co/deepseek-ai/DeepSeek-OCR)

## License

This project uses DeepSeek-OCR model. Please refer to the model's license on HuggingFace for usage terms.
# deepseek_ocr
