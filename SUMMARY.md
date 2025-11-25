# DeepSeek-OCR Offline Pipeline - Project Summary

## What This Does

Converts Excel files to JSON using offline OCR processing:

```
Excel (.xlsx/.xls) → PDF → DeepSeek-OCR → JSON
```

## Key Files

| File | Purpose |
|------|---------|
| [pipeline.py](pipeline.py) | Main script - runs complete workflow |
| [excel_to_pdf.py](excel_to_pdf.py) | Converts Excel files to PDF |
| [deepseek_ocr.py](deepseek_ocr.py) | OCR processing with DeepSeek model |
| [QUICKSTART.md](QUICKSTART.md) | Fast setup guide |
| [README.md](README.md) | Full documentation |

## Folders

- `input/` - Place your Excel files here
- `output/` - PDF and JSON results appear here

## Quick Commands

```bash
# Setup (one time)
pip install openpyxl pandas Pillow reportlab pdf2image
pip install vllm

# OR for nightly build:
# pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly --extra-index-url https://download.pytorch.org/whl/cu129

# Run pipeline
python pipeline.py

# Create sample data for testing
python create_sample_excel.py
```

## Technical Details

**Model:** DeepSeek-OCR (deepseek-ai/DeepSeek-OCR)
**Framework:** vLLM for efficient inference
**Input:** Excel files (.xlsx, .xls, .xlsm)
**Output:** JSON with extracted text per page

## JSON Output Structure

```json
{
  "source_pdf": "output/file.pdf",
  "total_pages": 2,
  "pages": [
    {
      "page": 1,
      "text": "Extracted text..."
    }
  ],
  "full_text": "All text combined..."
}
```

## Requirements

- Python 3.8+
- GPU recommended (CUDA)
- ~10GB disk space for model
- poppler-utils (system package)

## Reference

Based on: https://docs.vllm.ai/projects/recipes/en/latest/DeepSeek/DeepSeek-OCR.html
