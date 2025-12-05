# Quick Start Guide

## TL;DR - Just Want to Extract Data?

```bash
# For Excel files (recommended):
python unified_pipeline.py input/yourfile.xlsx

# For PDF files:
python unified_pipeline.py input/yourfile.pdf

# Output will be saved as: yourfile_output.json
```

That's it! 🎉

---

## Setup (5 minutes)

### 1. Install Dependencies

```bash
pip install pandas openpyxl azure-ai-documentintelligence azure-core python-dotenv
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

### 2. Configure Azure (Only for PDF/OCR)

If you only need Excel extraction, **skip this step**.

For PDF processing, create a `.env` file:

```bash
# .env
DOCUMENTINTELLIGENCE_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
DOCUMENTINTELLIGENCE_API_KEY=your-api-key-here
```

### 3. Test It

```bash
# Test with an Excel file
python unified_pipeline.py input/ocr_dummy_excel.xlsx

# Check output
cat input/ocr_dummy_excel_output.json
```

---

## Common Use Cases

### Use Case 1: Extract Excel Data

**Scenario**: You have an Excel file with financial data, and you need it as JSON.

```bash
python unified_pipeline.py financial_report.xlsx
```

**Output**: `financial_report_output.json`
```json
{
  "sheets": [
    {
      "sheet_name": "Q1 Results",
      "data": [
        {"Revenue": 100000, "Expenses": 75000, "Profit": 25000},
        ...
      ]
    }
  ]
}
```

---

### Use Case 2: Extract PDF Tables

**Scenario**: You have a PDF report with tables that you need to analyze.

```bash
python unified_pipeline.py report.pdf
```

**Output**: `report_output.json`
```json
{
  "pages": [...],
  "tables": [
    {
      "row_count": 10,
      "column_count": 5,
      "cells": [...]
    }
  ]
}
```

---

### Use Case 3: Batch Process Multiple Files

**Scenario**: You have a folder full of Excel files to convert.

```bash
# Create a simple bash script
for file in input/*.xlsx; do
    python unified_pipeline.py "$file" --output-dir output/
done
```

Or use Python:

```python
# batch_process.py
from pathlib import Path
from unified_pipeline import UnifiedPipeline

pipeline = UnifiedPipeline()
input_dir = Path("input/")
output_dir = Path("output/")

for file_path in input_dir.glob("*.xlsx"):
    print(f"Processing {file_path.name}...")
    result = pipeline.process_file(str(file_path))
    pipeline.save_output(result, str(file_path), str(output_dir))

print("✅ All files processed!")
```

Run it:
```bash
python batch_process.py
```

---

### Use Case 4: Integrate with Your Code

**Scenario**: You want to use the pipeline in your own Python application.

```python
from unified_pipeline import UnifiedPipeline

# Initialize
pipeline = UnifiedPipeline()

# Extract data
data = pipeline.process_file("myfile.xlsx")

# Now you have a Python dictionary
print(f"Found {len(data['sheets'])} sheets")

for sheet in data['sheets']:
    print(f"Sheet: {sheet['sheet_name']}")
    print(f"Rows: {sheet['row_count']}")

    # Access the data
    for row in sheet['data']:
        print(row)
```

---

## Troubleshooting

### "Module not found"
```bash
pip install pandas openpyxl azure-ai-documentintelligence python-dotenv
```

### "Azure credentials not found"
- Only needed for PDF processing
- Create `.env` file with your Azure credentials
- Or skip Azure and use Excel files only

### "Invalid request" for Excel file
- Your "Excel" file might be in a different format
- Check actual format: `file yourfile.xlsx`
- Use pandas method explicitly: `python excel_to_json_simple.py`

### Output has "NaN" values
- That's normal - empty cells show as NaN
- You can clean them in post-processing if needed

---

## File Structure

```
your-project/
├── input/                    # Put your files here
│   ├── data.xlsx
│   └── report.pdf
│
├── output/                   # Processed files go here (optional)
│   ├── data_output.json
│   └── report_output.json
│
├── unified_pipeline.py       # Main script (use this!)
├── excel_to_json_simple.py   # Alternative for Excel only
├── sample_analyze_layout.py  # Alternative for Azure OCR
│
├── .env                      # Azure credentials (create this)
├── requirements.txt          # Dependencies
│
└── PIPELINE_GUIDE.md         # Detailed documentation
```

---

## Next Steps

1. ✅ **Basic usage**: You now know how to extract data
2. 📚 **Learn more**: Read [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for detailed info
3. 🏗️ **Architecture**: Check [ARCHITECTURE.md](ARCHITECTURE.md) to understand how it works
4. 🔧 **Customize**: Modify the scripts for your specific needs

---

## Quick Reference

| Task | Command |
|------|---------|
| Extract Excel | `python unified_pipeline.py file.xlsx` |
| Extract PDF | `python unified_pipeline.py file.pdf` |
| Force Azure OCR | `python unified_pipeline.py file.xlsx --method azure` |
| Custom output dir | `python unified_pipeline.py file.xlsx --output-dir ./results/` |
| Batch process | Loop over files with bash/python |

---

## Need Help?

1. Check the error message - they're usually descriptive
2. Read [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for detailed explanations
3. Review [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system
4. Check Azure credentials if using PDF processing

---

## Examples in Action

### Example 1: Simple Excel Extraction
```bash
$ python unified_pipeline.py budget.xlsx

============================================================
Processing Excel file: budget.xlsx
Method: auto
============================================================

📊 Using Direct Extraction (pandas)...
  ├─ Processing sheet: 2024_Budget
  │  ├─ Rows: 50
  │  └─ Columns: 8
  └─ ✅ Extraction complete

💾 Output saved to: budget_output.json

============================================================
✅ Pipeline completed successfully!
============================================================
```

### Example 2: PDF with Tables
```bash
$ python unified_pipeline.py invoice.pdf

============================================================
Processing PDF file: invoice.pdf
============================================================

☁️  Using Azure Document Intelligence OCR...
  ├─ Uploading file to Azure...
  ├─ Analyzing document...
  ├─ Found 2 page(s)
  ├─ Found 1 table(s)
  └─ ✅ Analysis complete

💾 Output saved to: invoice_output.json

============================================================
✅ Pipeline completed successfully!
============================================================
```

---

Happy extracting! 🚀
