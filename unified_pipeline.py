"""
Unified Pipeline for Excel/PDF to JSON Conversion
=================================================

This script provides a complete pipeline that:
1. Accepts Excel (.xlsx) or PDF files as input
2. For Excel: Offers two paths:
   a) Direct extraction using pandas (fast, accurate for clean Excel files)
   b) Convert to PDF → OCR with Azure Document Intelligence (for complex layouts)
3. For PDF: Uses Azure Document Intelligence OCR
4. Outputs structured JSON

Usage:
    python unified_pipeline.py <file_path> [--method direct|azure]
"""

import os
import json
import argparse
from pathlib import Path

# Excel processing
import pandas as pd
from openpyxl import load_workbook

# Azure Document Intelligence
from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from dotenv import load_dotenv


class UnifiedPipeline:
    def __init__(self):
        """Initialize the pipeline with Azure credentials"""
        load_dotenv()
        self.endpoint = os.getenv("DOCUMENTINTELLIGENCE_ENDPOINT")
        self.key = os.getenv("DOCUMENTINTELLIGENCE_API_KEY")

        if self.endpoint and self.key:
            self.azure_client = DocumentIntelligenceClient(
                self.endpoint,
                AzureKeyCredential(self.key)
            )
        else:
            self.azure_client = None
            print("Warning: Azure credentials not found. Azure OCR will not be available.")

    def process_file(self, file_path, method="auto"):
        """
        Main entry point - processes any supported file type

        Args:
            file_path: Path to the input file
            method: "direct" (pandas), "azure" (OCR), or "auto" (choose best)

        Returns:
            dict: Structured JSON data
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_ext = file_path.suffix.lower()

        # Route to appropriate handler
        if file_ext in ['.xlsx', '.xls']:
            return self._process_excel(file_path, method)
        elif file_ext == '.pdf':
            return self._process_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")

    def _process_excel(self, file_path, method):
        """Process Excel files using specified method"""
        print(f"\n{'='*60}")
        print(f"Processing Excel file: {file_path.name}")
        print(f"Method: {method}")
        print(f"{'='*60}\n")

        if method == "direct" or method == "auto":
            # Method 1: Direct pandas extraction (recommended for Excel)
            return self._extract_excel_direct(file_path)
        elif method == "azure":
            # Method 2: Azure Document Intelligence OCR
            if not self.azure_client:
                raise ValueError("Azure credentials not configured")
            return self._extract_with_azure(file_path)
        else:
            raise ValueError(f"Unknown method: {method}")

    def _process_pdf(self, file_path):
        """Process PDF files using Azure Document Intelligence"""
        print(f"\n{'='*60}")
        print(f"Processing PDF file: {file_path.name}")
        print(f"{'='*60}\n")

        if not self.azure_client:
            raise ValueError("Azure credentials required for PDF processing")

        return self._extract_with_azure(file_path)

    def _extract_excel_direct(self, file_path):
        """
        Extract data directly from Excel using pandas
        This is the RECOMMENDED method for Excel files
        """
        print("📊 Using Direct Extraction (pandas)...")

        excel_file = pd.ExcelFile(file_path)

        output_data = {
            "file_name": file_path.name,
            "file_type": "excel",
            "extraction_method": "direct_pandas",
            "sheets": []
        }

        for sheet_name in excel_file.sheet_names:
            print(f"  ├─ Processing sheet: {sheet_name}")

            df = pd.read_excel(file_path, sheet_name=sheet_name)

            sheet_data = {
                "sheet_name": sheet_name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist(),
                "data": df.to_dict(orient='records')
            }

            output_data["sheets"].append(sheet_data)
            print(f"  │  ├─ Rows: {len(df)}")
            print(f"  │  └─ Columns: {len(df.columns)}")

        print("  └─ ✅ Extraction complete\n")
        return output_data

    def _extract_with_azure(self, file_path):
        """
        Extract data using Azure Document Intelligence OCR
        Works for PDF, DOCX, PPTX, and images
        """
        print("☁️  Using Azure Document Intelligence OCR...")

        with open(file_path, "rb") as f:
            file_bytes = f.read()

        print("  ├─ Uploading file to Azure...")
        poller = self.azure_client.begin_analyze_document(
            model_id="prebuilt-layout",
            body=file_bytes
        )

        print("  ├─ Analyzing document...")
        result = poller.result()

        output_data = {
            "file_name": file_path.name,
            "file_type": file_path.suffix.lower()[1:],
            "extraction_method": "azure_document_intelligence",
            "pages": [],
            "tables": []
        }

        # Extract pages and text
        if result.pages:
            print(f"  ├─ Found {len(result.pages)} page(s)")
            for page in result.pages:
                page_data = {
                    "page_number": page.page_number,
                    "lines": [line.content for line in page.lines] if page.lines else []
                }
                output_data["pages"].append(page_data)

        # Extract tables
        if result.tables:
            print(f"  ├─ Found {len(result.tables)} table(s)")
            for i, table in enumerate(result.tables):
                table_data = {
                    "table_index": i,
                    "row_count": table.row_count,
                    "column_count": table.column_count,
                    "cells": []
                }

                for cell in table.cells:
                    cell_data = {
                        "row_index": cell.row_index,
                        "column_index": cell.column_index,
                        "content": cell.content
                    }
                    table_data["cells"].append(cell_data)

                output_data["tables"].append(table_data)
        else:
            print("  ├─ No tables found")

        print("  └─ ✅ Analysis complete\n")
        return output_data

    def save_output(self, data, file_path, output_dir=None):
        """Save extracted data to JSON file"""
        file_path = Path(file_path)

        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(exist_ok=True)
            output_path = output_dir / f"{file_path.stem}_output.json"
        else:
            output_path = file_path.parent / f"{file_path.stem}_output.json"

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        print(f"💾 Output saved to: {output_path}")
        return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Unified pipeline for Excel/PDF to JSON conversion"
    )
    parser.add_argument(
        "file_path",
        help="Path to input file (Excel or PDF)"
    )
    parser.add_argument(
        "--method",
        choices=["direct", "azure", "auto"],
        default="auto",
        help="Extraction method (default: auto)"
    )
    parser.add_argument(
        "--output-dir",
        help="Output directory for JSON file (default: same as input)"
    )

    args = parser.parse_args()

    # Initialize pipeline
    pipeline = UnifiedPipeline()

    try:
        # Process file
        result = pipeline.process_file(args.file_path, method=args.method)

        # Save output
        output_path = pipeline.save_output(result, args.file_path, args.output_dir)

        print("\n" + "="*60)
        print("✅ Pipeline completed successfully!")
        print("="*60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
