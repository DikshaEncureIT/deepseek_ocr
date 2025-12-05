# Data Extraction Pipeline Guide

## Overview

This project provides multiple ways to extract data from Excel and PDF files and convert them to structured JSON format.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        INPUT FILES                               │
│                                                                   │
│    Excel (.xlsx)              PDF (.pdf)         Images/Docs     │
└────────┬──────────────────────────┬──────────────────┬──────────┘
         │                          │                   │
         ├──────────┬───────────────┴───────────────────┘
         │          │
         │          │
    ┌────▼────┐  ┌─▼──────────────────────────┐
    │ Method  │  │ Method 2: Azure Document   │
    │ 1:      │  │ Intelligence OCR            │
    │ Direct  │  │                             │
    │ Pandas  │  │ • Handles complex layouts   │
    │         │  │ • Works with scanned docs   │
    │ ✓ Fast  │  │ • Extracts from images      │
    │ ✓ Acc.  │  │ • Multi-format support      │
    └────┬────┘  └────────────┬────────────────┘
         │                    │
         └────────┬───────────┘
                  │
         ┌────────▼─────────┐
         │  Structured JSON  │
         │                   │
         │  • Sheets/Pages   │
         │  • Tables         │
         │  • Text content   │
         └───────────────────┘
```

## Components

### 1. **unified_pipeline.py** (Recommended - All-in-One Solution)

**Purpose**: Single entry point that intelligently routes to the best extraction method

**Features**:
- Automatically detects file type
- Chooses optimal extraction method
- Unified output format
- Error handling and logging

**Usage**:
```bash
# Excel file - uses direct pandas extraction (fast & accurate)
python unified_pipeline.py input/myfile.xlsx

# PDF file - uses Azure OCR
python unified_pipeline.py input/myfile.pdf

# Force Azure OCR for Excel (e.g., for scanned Excel images)
python unified_pipeline.py input/myfile.xlsx --method azure

# Specify output directory
python unified_pipeline.py input/myfile.xlsx --output-dir output/
```

**When to use**:
- ✅ Default choice for any file
- ✅ When you want automatic method selection
- ✅ For production pipelines

---

### 2. **excel_to_json_simple.py** (Excel Direct Extraction)

**Purpose**: Fast, accurate extraction directly from Excel files using pandas

**Features**:
- Reads native Excel format
- Preserves all data types
- Handles multiple sheets
- Fast processing

**Usage**:
```bash
python excel_to_json_simple.py
# (Edit file_path variable in the script)
```

**When to use**:
- ✅ Excel files with structured data
- ✅ When you need 100% accuracy
- ✅ For clean, non-scanned Excel files
- ❌ Don't use for scanned Excel images

---

### 3. **sample_analyze_layout.py** (Azure OCR)

**Purpose**: OCR-based extraction using Azure Document Intelligence

**Features**:
- Handles PDFs, images, and Office docs
- Extracts text and layout
- Works with scanned documents
- Cloud-based processing

**Usage**:
```bash
python sample_analyze_layout.py
# (Edit file_path variable in the script)
```

**When to use**:
- ✅ PDF files
- ✅ Scanned documents
- ✅ Images (JPG, PNG, etc.)
- ✅ Complex layouts
- ❌ Don't use for native Excel (use pandas instead)

**Limitations**:
- ⚠️ Table extraction doesn't work for XLSX files
- ⚠️ Requires Azure credentials
- ⚠️ API costs apply

---

### 4. **azure_ocr_excel.py** & **excel_to_json_azure.py** (Legacy/Specific Use)

**Purpose**: Specialized scripts for specific workflows

**When to use**:
- When you have existing workflows that depend on them
- For specific edge cases

---

## How They Link Together

### Scenario 1: Processing Clean Excel Files

```python
# Best approach: Use unified_pipeline.py or excel_to_json_simple.py

# Option A: Unified pipeline (recommended)
python unified_pipeline.py input/data.xlsx

# Option B: Direct script
python excel_to_json_simple.py
```

**Flow**:
```
Excel File → pandas reads natively → Structured JSON
(Fast, accurate, no OCR needed)
```

---

### Scenario 2: Processing PDF Files

```python
# Use unified_pipeline.py or sample_analyze_layout.py

# Option A: Unified pipeline (recommended)
python unified_pipeline.py input/document.pdf

# Option B: Direct Azure script
python sample_analyze_layout.py
```

**Flow**:
```
PDF File → Azure Document Intelligence → OCR Analysis → JSON
(Handles text, tables, complex layouts)
```

---

### Scenario 3: Processing Scanned Excel Images

Sometimes you might have an Excel file that's actually a scanned image.

```python
# Use Azure OCR method
python unified_pipeline.py input/scanned_excel.xlsx --method azure
```

**Flow**:
```
Scanned Excel → Azure OCR → Extract text/tables → JSON
(OCR extracts visible content)
```

---

### Scenario 4: Batch Processing Multiple Files

```python
# Create a batch script

import os
from unified_pipeline import UnifiedPipeline

pipeline = UnifiedPipeline()

input_dir = "input/"
output_dir = "output/"

for filename in os.listdir(input_dir):
    if filename.endswith(('.xlsx', '.pdf')):
        file_path = os.path.join(input_dir, filename)
        print(f"Processing {filename}...")

        result = pipeline.process_file(file_path)
        pipeline.save_output(result, file_path, output_dir)
```

---

## Decision Tree: Which Script to Use?

```
Start: What type of file do you have?
│
├─ Excel (.xlsx, .xls)
│  │
│  ├─ Is it a native Excel file (not scanned)?
│  │  └─ YES → Use: unified_pipeline.py (default)
│  │           or excel_to_json_simple.py
│  │           ✓ Fast, accurate
│  │
│  └─ Is it scanned/image-based?
│     └─ YES → Use: unified_pipeline.py --method azure
│                or sample_analyze_layout.py
│                ✓ OCR extraction
│
├─ PDF (.pdf)
│  └─ Use: unified_pipeline.py
│         or sample_analyze_layout.py
│         ✓ OCR with table extraction
│
└─ Images (JPG, PNG, etc.)
   └─ Use: sample_analyze_layout.py
          ✓ OCR extraction
```

---

## Output Format

All scripts produce JSON with this general structure:

### For Excel (Direct Extraction):
```json
{
  "file_name": "myfile.xlsx",
  "file_type": "excel",
  "extraction_method": "direct_pandas",
  "sheets": [
    {
      "sheet_name": "Sheet1",
      "row_count": 73,
      "column_count": 11,
      "columns": ["Column1", "Column2", ...],
      "data": [
        {"Column1": "value1", "Column2": "value2", ...},
        ...
      ]
    }
  ]
}
```

### For PDF/Azure OCR:
```json
{
  "file_name": "document.pdf",
  "file_type": "pdf",
  "extraction_method": "azure_document_intelligence",
  "pages": [
    {
      "page_number": 1,
      "lines": ["Line 1 text", "Line 2 text", ...]
    }
  ],
  "tables": [
    {
      "table_index": 0,
      "row_count": 10,
      "column_count": 5,
      "cells": [
        {"row_index": 0, "column_index": 0, "content": "Header1"},
        ...
      ]
    }
  ]
}
```

---

## Setup & Configuration

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Azure Credentials (for OCR)

Create a `.env` file:
```env
DOCUMENTINTELLIGENCE_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
DOCUMENTINTELLIGENCE_API_KEY=your-api-key-here
```

### 3. Test Your Setup

```bash
# Test Excel extraction
python unified_pipeline.py input/sample.xlsx

# Test PDF extraction (requires Azure)
python unified_pipeline.py input/sample.pdf
```

---

## Performance Comparison

| Method | Speed | Accuracy | Best For |
|--------|-------|----------|----------|
| **Pandas Direct** | ⚡⚡⚡ Very Fast | 100% | Native Excel files |
| **Azure OCR** | 🐌 Slower | 90-95% | PDFs, scanned docs, images |

---

## Integration Examples

### Example 1: Building a Web API

```python
from flask import Flask, request, jsonify
from unified_pipeline import UnifiedPipeline

app = Flask(__name__)
pipeline = UnifiedPipeline()

@app.route('/extract', methods=['POST'])
def extract():
    file = request.files['file']
    file_path = f"/tmp/{file.filename}"
    file.save(file_path)

    result = pipeline.process_file(file_path)
    return jsonify(result)
```

### Example 2: Automated Processing Pipeline

```python
import schedule
import time
from unified_pipeline import UnifiedPipeline
from pathlib import Path

pipeline = UnifiedPipeline()

def process_new_files():
    """Process any new files in the input directory"""
    input_dir = Path("input/")
    output_dir = Path("output/")

    for file_path in input_dir.glob("*"):
        if file_path.suffix in ['.xlsx', '.pdf']:
            output_file = output_dir / f"{file_path.stem}_output.json"

            if not output_file.exists():
                print(f"Processing {file_path.name}...")
                result = pipeline.process_file(str(file_path))
                pipeline.save_output(result, str(file_path), str(output_dir))

# Run every hour
schedule.every().hour.do(process_new_files)

while True:
    schedule.run_pending()
    time.sleep(60)
```

---

## Troubleshooting

### Issue: "Module not found"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Azure credentials not found"
**Solution**: Create `.env` file with your Azure credentials

### Issue: "Table extraction not working for Excel"
**Solution**: This is a known Azure limitation. Use `excel_to_json_simple.py` instead

### Issue: "File corrupted or format unsupported"
**Solution**:
- Check if file is actually the format it claims to be: `file yourfile.xlsx`
- Try converting: `libreoffice --headless --convert-to xlsx yourfile.xlsx`

---

## Summary

| Goal | Use This |
|------|----------|
| Extract Excel data | `unified_pipeline.py` (default) |
| Extract PDF data | `unified_pipeline.py` or `sample_analyze_layout.py` |
| Batch processing | `unified_pipeline.py` in a loop |
| Maximum accuracy for Excel | `excel_to_json_simple.py` |
| OCR for any format | `sample_analyze_layout.py` |
| Production use | `unified_pipeline.py` |
