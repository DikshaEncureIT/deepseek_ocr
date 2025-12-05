# How to Use the Enhanced DeepSeek-OCR Pipeline

## 🎯 Overview

This pipeline converts Excel files to structured JSON with high accuracy using:
1. **Excel → OCR-Optimized PDF** (larger fonts, better spacing)
2. **PDF → High-Quality Images** (300 DPI)
3. **DeepSeek-OCR → Structured JSON** (tables, metadata, markdown)

## 📁 Current Status

✅ You already have an Excel file ready:
- **Input**: `input/PR-38067-YEAR Updates(1).xlsx`
- **Output**: `output/PR-38067-YEAR Updates(1).pdf` (old version)

## 🚀 Quick Start

### Option 1: Run with Recommended Settings (Best Accuracy)

```bash
# This will process the Excel file with optimal settings
python pipeline.py
```

**What this does:**
- Reads Excel from `input/` folder
- Converts to OCR-optimized PDF (300 DPI)
- Extracts structured data with DeepSeek-OCR
- Saves JSON to `output/`

**Expected output:**
```
output/
├── PR-38067-YEAR Updates(1).pdf          # OCR-optimized PDF
└── PR-38067-YEAR Updates(1)_ocr.json     # Structured JSON
```

### Option 2: High-Quality Mode (Maximum Accuracy, Slower)

```bash
# Use 400 DPI for even better accuracy
python pipeline.py --dpi 400
```

**Best for:**
- Complex tables
- Small text
- Critical data extraction

### Option 3: Fast Mode (Lower Accuracy, Faster)

```bash
# Use 200 DPI for faster processing
python pipeline.py --dpi 200
```

**Best for:**
- Simple tables
- Testing
- Quick previews

## 📊 What You'll Get

### 1. OCR-Optimized PDF
- Larger, clearer fonts
- High-contrast colors
- Better spacing
- Clear table borders
- Auto landscape for wide tables

### 2. Structured JSON Output

```json
{
  "source_pdf": "output/PR-38067-YEAR Updates(1).pdf",
  "source_excel": "input/PR-38067-YEAR Updates(1).xlsx",
  "total_pages": 5,
  "processing_date": "2025-11-26T18:30:00",
  "ocr_settings": {
    "dpi": 300,
    "model": "deepseek-ai/DeepSeek-OCR",
    "extract_tables": true
  },
  "pages": [
    {
      "page": 1,
      "text": "Full text from page 1...",
      "markdown": "| Header 1 | Header 2 |\n|----------|----------|\n| Data 1   | Data 2   |",
      "has_tables": true,
      "extraction_successful": true
    }
  ],
  "full_text": "Complete text from all pages...",
  "full_markdown": "# Complete markdown document with all tables...",
  "has_tables": true,
  "successful_pages": 5,
  "failed_pages": 0,
  "excel_sheets": {
    "Sheet1": {
      "rows": 100,
      "columns": 10,
      "column_names": ["Column 1", "Column 2", ...]
    }
  }
}
```

## 🎛️ Advanced Options

### Custom DPI Setting

```bash
# Adjust quality vs speed
python pipeline.py --dpi 350
```

**DPI Guide:**
- **150-200**: Fast, good for simple text (3-5s per page on GPU)
- **300**: Recommended for tables (5-10s per page on GPU)
- **400-600**: Maximum accuracy for complex tables (10-20s per page on GPU)

### Disable OCR Optimization (Not Recommended)

```bash
# Use standard PDF formatting
python pipeline.py --no-optimize
```

**Note**: This will reduce accuracy significantly!

## 📈 Expected Processing Time

For your file: `PR-38067-YEAR Updates(1).xlsx`

### With GPU (NVIDIA RTX 3060 or better):
- **DPI 200**: ~2-3 minutes total
- **DPI 300**: ~5-8 minutes total
- **DPI 400**: ~10-15 minutes total

### With CPU only:
- **DPI 200**: ~10-15 minutes total
- **DPI 300**: ~20-30 minutes total
- **DPI 400**: ~40-60 minutes total

**First run**: Add 2-5 minutes for model download

## 🔍 Verifying the Output

### Check JSON Structure

```bash
# View the JSON output (if jq is installed)
cat output/PR-38067-YEAR\ Updates\(1\)_ocr.json | jq .

# Or just view it
cat output/PR-38067-YEAR\ Updates\(1\)_ocr.json
```

### Key Metrics to Check

```bash
# Quick check with grep
grep -E "(successful_pages|failed_pages|has_tables)" output/*_ocr.json
```

**Good results:**
- `successful_pages`: Should equal total_pages
- `failed_pages`: Should be 0
- `has_tables`: Should be true

## 🐛 Troubleshooting

### Issue: Model not loading

**Solution 1**: Ensure dependencies are installed
```bash
pip install -r requirements.txt
```

**Solution 2**: Check system dependencies
```bash
# Ubuntu/Debian
sudo apt-get install poppler-utils

# macOS
brew install poppler
```

### Issue: Out of memory

**Solution**: Reduce DPI
```bash
python pipeline.py --dpi 200
```

### Issue: Low accuracy / missing text

**Solution 1**: Increase DPI
```bash
python pipeline.py --dpi 400
```

**Solution 2**: Check Excel formatting
- Ensure tables have clear borders
- Avoid merged cells
- Use standard fonts

### Issue: Processing too slow

**Solution 1**: Use GPU if available
- Check: `nvidia-smi` (should show GPU)
- Pipeline will automatically use GPU if detected

**Solution 2**: Reduce DPI
```bash
python pipeline.py --dpi 200
```

## 📝 Step-by-Step Example

Let's process your current Excel file:

```bash
# 1. Check current status
ls -lh input/ output/

# 2. Run the pipeline (recommended settings)
python pipeline.py

# 3. Watch the progress
# You'll see:
# - Step 1: Excel → PDF conversion
# - Step 2: PDF → OCR processing
# - Statistics and timing

# 4. Check the results
ls -lh output/
# Should show:
# - PR-38067-YEAR Updates(1).pdf (new OCR-optimized version)
# - PR-38067-YEAR Updates(1)_ocr.json (structured data)

# 5. View the JSON
cat output/PR-38067-YEAR\ Updates\(1\)_ocr.json | head -50

# 6. Check statistics
grep -A 5 "successful_pages" output/*_ocr.json
```

## 🎯 What to Expect

### Console Output Example:

```
================================================================================
DeepSeek-OCR High-Accuracy Pipeline
Excel → PDF → OCR → Structured JSON
================================================================================
Started: 2025-11-26 18:30:00
Input folder: input
Output folder: output
DPI setting: 300 (higher = better accuracy)
OCR optimization: Enabled
================================================================================

================================================================================
[STEP 1/2] Converting Excel files to OCR-optimized PDF
================================================================================
Converting input/PR-38067-YEAR Updates(1).xlsx to PDF (OCR optimized: True)...
PDF created successfully: output/PR-38067-YEAR Updates(1).pdf
  Sheets processed: 3
  Page orientation: Landscape

✓ Step 1 completed in 2.45 seconds
  Converted 1 Excel file(s) to PDF

================================================================================
[STEP 2/2] Processing PDFs with DeepSeek-OCR
================================================================================
This step may take several minutes depending on:
  - Number of pages in the PDFs
  - DPI setting (higher DPI = slower but more accurate)
  - Whether using CPU or GPU
--------------------------------------------------------------------------------

Loading DeepSeek-OCR model: deepseek-ai/DeepSeek-OCR
Using device: cuda (or cpu)
Model loaded successfully!

Found 1 PDF file(s) to process

============================================================
Processing PDF 1/1: PR-38067-YEAR Updates(1).pdf
============================================================

Converting PDF to images: output/PR-38067-YEAR Updates(1).pdf
  Using DPI: 300 (higher DPI = better OCR accuracy)
  Created image 1/5: PR-38067-YEAR Updates(1)_page_1.png
  Created image 2/5: PR-38067-YEAR Updates(1)_page_2.png
  ...

Processing page 1/5...
  Processing with prompt: <image>...
  ✓ Page 1 processed successfully
    - Text extracted: 2459 characters
    - Tables detected: Yes

Processing page 2/5...
  ...

============================================================
✓ Results saved to: output/PR-38067-YEAR Updates(1)_ocr.json
  - Total pages: 5
  - Successful pages: 5
  - Failed pages: 0
  - Tables detected: Yes
  - Total text extracted: 12847 characters
============================================================

================================================================================
✓ Pipeline completed successfully!
================================================================================
Step 1 (Excel → PDF): 2.45 seconds
Step 2 (PDF → JSON): 187.23 seconds
Total time: 189.68 seconds

Output location: output/
  - PDF files: *.pdf
  - JSON results: *_ocr.json

JSON structure includes:
  - Full text extraction
  - Markdown formatted content with tables
  - Page-by-page results
  - Excel sheet metadata
  - Processing statistics
================================================================================
```

## 💡 Tips for Best Results

1. **First Run**: Be patient during model download (one-time, ~5 minutes)
2. **Use GPU**: If available, processing is 10-50x faster
3. **DPI 300**: Best balance of speed and accuracy for tables
4. **Check Output**: Always verify `successful_pages` in JSON
5. **Excel Quality**: Clean, well-formatted tables give best results

## 📞 Need Help?

1. Check [README_UPDATED.md](README_UPDATED.md) for full documentation
2. Review [IMPROVEMENTS.md](IMPROVEMENTS.md) for technical details
3. Check JSON output for error messages
4. Verify all dependencies are installed

## ✅ Ready to Go!

You're all set! Just run:

```bash
python pipeline.py
```

And watch your Excel file transform into structured JSON with high accuracy! 🚀
