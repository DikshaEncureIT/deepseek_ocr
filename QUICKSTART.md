# Quick Start Guide

## Installation (5 minutes)

```bash
# 1. Install system dependencies (Ubuntu/Debian)
sudo apt-get update && sudo apt-get install -y poppler-utils

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate

# 3. Install Python packages
pip install openpyxl pandas Pillow reportlab pdf2image

# Install vLLM (choose easiest option):
pip install vllm

# OR use nightly build for latest features:
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly --extra-index-url https://download.pytorch.org/whl/cu129
```

## Usage (2 steps)

```bash
# Step 1: Place Excel files in input/ folder
cp your-file.xlsx input/

# Step 2: Run pipeline
python pipeline.py
```

## Output

Check `output/` folder for:
- `your-file.pdf` - Converted PDF
- `your-file_ocr.json` - OCR results in JSON format

## Example JSON Output

```json
{
  "source_pdf": "output/your-file.pdf",
  "total_pages": 2,
  "pages": [
    {
      "page": 1,
      "text": "Your extracted text here..."
    }
  ],
  "full_text": "Complete text from all pages..."
}
```

## Troubleshooting

**Issue:** `pdf2image.exceptions.PDFInfoNotInstalledError`
```bash
sudo apt-get install poppler-utils
```

**Issue:** Model download is slow
```bash
# Set cache directory with more space
export HF_HOME=/path/to/large/disk
```

**Issue:** CUDA out of memory
- Use a machine with more GPU memory
- Process fewer files at once

## Advanced Options

```bash
# Custom folders
python pipeline.py --input-folder my_data --output-folder results

# Check GPU availability
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```
