# DeepSeek-OCR Pipeline: Excel → PDF → JSON

High-accuracy data extraction pipeline that converts Excel files to structured JSON using DeepSeek-OCR with optimized settings for maximum accuracy.

## 🎯 Features

- **Complete Pipeline**: Excel → OCR-Optimized PDF → Structured JSON
- **High Accuracy**: Optimized for table and structured data extraction
- **Structured Output**: JSON with markdown tables, metadata, and page-by-page results
- **Configurable Quality**: Adjustable DPI and optimization settings
- **Progress Tracking**: Detailed logging and statistics
- **Metadata Preservation**: Maintains Excel sheet information in final output

## 📋 Flow Overview

```
┌──────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Excel Files  │────▶│ OCR-Optimized    │────▶│ Structured JSON │
│ (.xlsx/.xls) │     │ PDF (300 DPI)    │     │ with Tables     │
└──────────────┘     └──────────────────┘     └─────────────────┘
      Step 1                Step 2                   Step 3
```

### Step 1: Excel to PDF Conversion
- Reads all sheets from Excel files
- Converts to PDF with **OCR-optimized formatting**:
  - Larger fonts (10-11pt) for better character recognition
  - Increased padding and spacing
  - High-contrast colors
  - Proper table borders and gridlines
  - Automatic landscape orientation for wide tables
  - Dynamic column width adjustment

### Step 2: PDF to Image Conversion
- Converts PDF pages to high-quality PNG images
- Default **300 DPI** (configurable: 150-600 DPI)
- Higher DPI = better accuracy but slower processing

### Step 3: DeepSeek-OCR Processing
- Processes images with DeepSeek-OCR model
- **Optimized prompts** for table extraction
- Extracts structured data including:
  - Raw text
  - Markdown formatted tables
  - Headers and data rows
  - Numerical data and dates
- Generates comprehensive JSON output

## 🚀 Quick Start

### 1. Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install system dependency (poppler for pdf2image)
# Ubuntu/Debian:
sudo apt-get install poppler-utils

# macOS:
brew install poppler
```

### 2. Place Excel Files

```bash
# Place your Excel files in the input folder
cp your-file.xlsx input/
```

### 3. Run Pipeline

```bash
# Basic usage (recommended defaults)
python pipeline.py

# High-quality mode (slower but more accurate)
python pipeline.py --dpi 400

# Custom folders
python pipeline.py --input-folder my_excel --output-folder results
```

## 📊 Output Structure

The pipeline generates two types of output files:

### 1. PDF Files (`*.pdf`)
- OCR-optimized PDF with enhanced formatting
- Larger fonts and better spacing
- High-contrast tables with clear borders

### 2. JSON Files (`*_ocr.json`)

```json
{
  "source_pdf": "path/to/file.pdf",
  "source_excel": "path/to/file.xlsx",
  "total_pages": 5,
  "processing_date": "2025-11-26T...",
  "ocr_settings": {
    "dpi": 300,
    "model": "deepseek-ai/DeepSeek-OCR",
    "extract_tables": true
  },
  "pages": [
    {
      "page": 1,
      "text": "raw extracted text...",
      "markdown": "| Header 1 | Header 2 |\n|----------|----------|\n| Data 1   | Data 2   |",
      "has_tables": true,
      "extraction_successful": true
    }
  ],
  "full_text": "complete text from all pages...",
  "full_markdown": "# Complete markdown with all tables...",
  "has_tables": true,
  "successful_pages": 5,
  "failed_pages": 0,
  "excel_sheets": {
    "Sheet1": {
      "rows": 100,
      "columns": 10,
      "column_names": ["Col1", "Col2", ...]
    }
  }
}
```

## ⚙️ Configuration Options

### Command-Line Arguments

```bash
python pipeline.py [OPTIONS]

Options:
  --input-folder TEXT    Input folder with Excel files (default: input)
  --output-folder TEXT   Output folder for PDF and JSON (default: output)
  --dpi INTEGER         DPI for image conversion (default: 300)
                        Range: 150-600
                        150-200: Fast, good for simple text
                        300: Recommended for tables (default)
                        400-600: High accuracy for complex tables
  --no-optimize         Disable PDF optimization (not recommended)
  --model TEXT          DeepSeek-OCR model name
                        (default: deepseek-ai/DeepSeek-OCR)
```

### DPI Settings Guide

| DPI | Speed | Accuracy | Use Case |
|-----|-------|----------|----------|
| 150-200 | ⚡ Fast | ⭐⭐⭐ Good | Simple text documents |
| 300 | ⚡ Moderate | ⭐⭐⭐⭐ Very Good | Tables and structured data (recommended) |
| 400-600 | 🐌 Slow | ⭐⭐⭐⭐⭐ Excellent | Complex tables, small text |

## 🎯 Optimization Tips for Best Accuracy

### 1. Excel File Preparation
- Use clear, well-formatted tables
- Avoid merged cells if possible
- Use consistent fonts (Arial, Helvetica recommended)
- Ensure adequate row/column spacing
- Use borders for table clarity

### 2. Pipeline Settings
- Use **DPI 300** (default) for most cases
- Enable OCR optimization (default)
- For complex tables: increase DPI to 400

### 3. Hardware Recommendations
- **GPU**: Dramatically faster processing (10-50x speedup)
- **CPU**: Works but slower, especially for high DPI
- **RAM**: 8GB minimum, 16GB+ recommended for large files

## 📝 Examples

### Example 1: Basic Usage
```bash
# Process all Excel files in input folder
python pipeline.py
```

**Output:**
```
DeepSeek-OCR High-Accuracy Pipeline
Excel → PDF → OCR → Structured JSON
================================================================================
Started: 2025-11-26 17:30:00
Input folder: input
Output folder: output
DPI setting: 300 (higher = better accuracy)
OCR optimization: Enabled

[STEP 1/2] Converting Excel files to OCR-optimized PDF
Converting input/data.xlsx to PDF (OCR optimized: True)...
PDF created successfully: output/data.pdf
  Sheets processed: 3
  Page orientation: Landscape

✓ Step 1 completed in 2.45 seconds
  Converted 1 Excel file(s) to PDF

[STEP 2/2] Processing PDFs with DeepSeek-OCR
Processing PDF 1/1: data.pdf
Converting PDF to images: output/data.pdf
  Using DPI: 300 (higher DPI = better OCR accuracy)
  Created image 1/5: data_page_1.png
  ...

✓ Pipeline completed successfully!
================================================================================
Step 1 (Excel → PDF): 2.45 seconds
Step 2 (PDF → JSON): 45.23 seconds
Total time: 47.68 seconds

Output location: output/
  - PDF files: *.pdf
  - JSON results: *_ocr.json
```

### Example 2: High-Quality Mode
```bash
# Process with higher DPI for better accuracy
python pipeline.py --dpi 400
```

### Example 3: Custom Folders
```bash
# Process files from custom locations
python pipeline.py \
  --input-folder ~/documents/excel_files \
  --output-folder ~/documents/results \
  --dpi 350
```

## 🔧 Individual Components

You can also run individual components separately:

### Excel to PDF Only
```bash
python excel_to_pdf.py [input_folder] [output_folder]
```

### PDF to JSON Only
```bash
python deepseek_ocr.py [pdf_folder] [output_folder]
```

## 🧪 Testing with Sample Data

```bash
# Create sample Excel file
python create_sample_excel.py

# Process the sample
python pipeline.py

# Check results
cat output/sample_data_ocr.json | jq .
```

## 📊 Performance Benchmarks

Approximate processing times per page:

| Hardware | DPI 200 | DPI 300 | DPI 400 |
|----------|---------|---------|---------|
| CPU (Intel i7) | 10-15s | 15-25s | 30-45s |
| GPU (NVIDIA RTX 3060) | 2-3s | 3-5s | 6-10s |
| GPU (NVIDIA A100) | 1-2s | 2-3s | 3-5s |

*Times vary based on table complexity and image size*

## 🐛 Troubleshooting

### Issue: "No PDF files found"
- Ensure Excel files are in the input folder
- Check file extensions (.xlsx, .xls, .xlsm)

### Issue: "poppler not found"
- Install poppler-utils system package
- Ubuntu: `sudo apt-get install poppler-utils`
- macOS: `brew install poppler`

### Issue: Low accuracy / missing text
- Increase DPI (try 400)
- Ensure Excel file is well-formatted
- Check if OCR optimization is enabled

### Issue: Out of memory
- Reduce DPI to 200
- Process fewer files at once
- Upgrade RAM (16GB+ recommended)

### Issue: Slow processing
- Use GPU if available
- Reduce DPI to 200-250
- Process files in smaller batches

## 📁 Project Structure

```
deepseekocr/
├── pipeline.py              # Main pipeline script
├── excel_to_pdf.py         # Excel to PDF converter (optimized)
├── deepseek_ocr.py         # DeepSeek-OCR processor
├── requirements.txt        # Python dependencies
├── README_UPDATED.md       # This file
├── input/                  # Place Excel files here
├── output/                 # Results (PDF and JSON)
└── temp/                   # Temporary images (auto-cleaned)
```

## 🔍 Key Improvements Over Basic OCR

1. **OCR-Optimized PDF Generation**
   - Larger fonts for better character recognition
   - Proper spacing and padding
   - High-contrast colors
   - Clear table borders

2. **Enhanced DeepSeek-OCR Prompts**
   - Specialized prompts for table extraction
   - Higher base_size (1536 vs 1024)
   - Higher image_size (1024 vs 640)
   - Table structure preservation

3. **Structured JSON Output**
   - Markdown formatted tables
   - Page-by-page results
   - Excel metadata preservation
   - Processing statistics

4. **Better Error Handling**
   - Graceful failure recovery
   - Detailed error messages
   - Processing statistics
   - Cleanup of temporary files

## 📄 License

This project uses the DeepSeek-OCR model. Please refer to the DeepSeek-OCR license for usage terms.

## 🙏 Credits

- **DeepSeek-OCR**: https://github.com/deepseek-ai/DeepSeek-OCR
- **ReportLab**: PDF generation
- **pdf2image**: PDF to image conversion
- **Pandas**: Excel file processing

## 💡 Tips for Production Use

1. **Batch Processing**: Process files in batches to manage memory
2. **GPU Usage**: Use GPU for significantly faster processing
3. **Error Logging**: Monitor failed_pages in JSON output
4. **Quality Checks**: Verify extraction accuracy on sample files first
5. **Backup**: Keep original Excel files as backup
6. **Validation**: Compare extracted data with source for critical applications

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the examples
3. Examine output JSON for error details
4. Check DeepSeek-OCR documentation

---

**Happy Data Extracting! 🚀**
