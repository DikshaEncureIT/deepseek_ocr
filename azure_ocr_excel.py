"""
Azure OCR Excel Extraction
Extracts data from Excel files using Azure Document Intelligence (OCR) and outputs to JSON
"""
import os
import json
import sys
from pathlib import Path
from typing import Dict, List, Any
from io import BytesIO
import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from PIL import Image

from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient


class AzureOCRExcelExtractor:
    """Extract data from Excel files using Azure Document Intelligence OCR"""

    def __init__(self, endpoint: str, api_key: str):
        """
        Initialize Azure Document Intelligence client

        Args:
            endpoint: Azure Document Intelligence endpoint URL
            api_key: Azure Document Intelligence API key
        """
        self.endpoint = endpoint
        self.api_key = api_key
        self.client = DocumentAnalysisClient(
            endpoint=self.endpoint,
            credential=AzureKeyCredential(self.api_key)
        )
        print(f"Azure Document Intelligence client initialized")
        print(f"Endpoint: {self.endpoint}")

    def extract_excel_structure(self, excel_path: str) -> Dict:
        """
        Extract structure and text data from Excel file

        Args:
            excel_path: Path to Excel file

        Returns:
            Dictionary with Excel structure and data
        """
        print(f"\nProcessing Excel file: {excel_path}")

        workbook = openpyxl.load_workbook(excel_path, data_only=True)
        excel_data = {
            "file_name": Path(excel_path).name,
            "file_path": excel_path,
            "sheet_count": len(workbook.sheetnames),
            "sheets": []
        }

        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            print(f"  Processing sheet: {sheet_name}")

            sheet_data = {
                "sheet_name": sheet_name,
                "max_row": sheet.max_row,
                "max_column": sheet.max_column,
                "cells": [],
                "tables": []
            }

            # Extract cell data
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        cell_data = {
                            "row": cell.row,
                            "column": cell.column,
                            "column_letter": cell.column_letter,
                            "coordinate": cell.coordinate,
                            "value": str(cell.value),
                            "data_type": str(cell.data_type)
                        }

                        # Add formatting info if available
                        if cell.font:
                            cell_data["font_name"] = cell.font.name
                            cell_data["font_size"] = cell.font.size
                            cell_data["font_bold"] = cell.font.bold

                        sheet_data["cells"].append(cell_data)

            # Convert cells to table format
            if sheet_data["cells"]:
                table = self._cells_to_table(sheet_data["cells"], sheet.max_row, sheet.max_column)
                sheet_data["tables"].append(table)

            excel_data["sheets"].append(sheet_data)

        workbook.close()
        return excel_data

    def _cells_to_table(self, cells: List[Dict], max_row: int, max_column: int) -> Dict:
        """
        Convert cell data to table structure

        Args:
            cells: List of cell dictionaries
            max_row: Maximum row number
            max_column: Maximum column number

        Returns:
            Table structure dictionary
        """
        # Create a grid
        grid = [[None for _ in range(max_column)] for _ in range(max_row)]

        # Fill grid with cell values
        for cell in cells:
            row_idx = cell["row"] - 1
            col_idx = cell["column"] - 1
            if row_idx < max_row and col_idx < max_column:
                grid[row_idx][col_idx] = cell["value"]

        # Convert grid to table with headers
        
        table = {
            "row_count": max_row,
            "column_count": max_column,
            "headers": grid[0] if grid else [],
            "rows": []
        }

        # Extract data rows
        for i, row in enumerate(grid):
            if i == 0:
                continue  # Skip header row
            row_data = {
                "row_number": i + 1,
                "values": row
            }
            # Create key-value pairs using headers
            if table["headers"]:
                row_data["data"] = {}
                for j, header in enumerate(table["headers"]):
                    if header and j < len(row):
                        row_data["data"][header] = row[j]

            table["rows"].append(row_data)

        return table

    def ocr_excel_with_azure(self, excel_path: str, temp_image_path: str = None) -> Dict:
        """
        Perform OCR on Excel file by converting to image first, then using Azure OCR

        Args:
            excel_path: Path to Excel file
            temp_image_path: Optional path to save temporary image

        Returns:
            OCR results from Azure Document Intelligence
        """
        print(f"\nPerforming Azure OCR on: {excel_path}")

        # For direct Excel analysis, we'll read the file as binary
        with open(excel_path, "rb") as f:
            file_bytes = f.read()

        # Use Azure's prebuilt-read model for OCR
        print("  Analyzing document with Azure Document Intelligence...")
        poller = self.client.begin_analyze_document(
            "prebuilt-read",
            document=file_bytes
        )
        result = poller.result()

        # Extract OCR results
        ocr_data = {
            "file_name": Path(excel_path).name,
            "model_id": result.model_id,
            "content": result.content,
            "pages": [],
            "tables": [],
            "paragraphs": [],
            "styles": []
        }

        # Extract pages
        for page in result.pages:
            page_data = {
                "page_number": page.page_number,
                "width": page.width,
                "height": page.height,
                "unit": page.unit,
                "lines": [],
                "words": []
            }

            # Extract lines
            if page.lines:
                for line in page.lines:
                    page_data["lines"].append({
                        "content": line.content,
                        "polygon": [{"x": p.x, "y": p.y} for p in line.polygon] if line.polygon else []
                    })

            # Extract words
            if page.words:
                for word in page.words:
                    page_data["words"].append({
                        "content": word.content,
                        "confidence": word.confidence,
                        "polygon": [{"x": p.x, "y": p.y} for p in word.polygon] if word.polygon else []
                    })

            ocr_data["pages"].append(page_data)

        # Extract tables if detected
        if result.tables:
            for table in result.tables:
                table_data = {
                    "row_count": table.row_count,
                    "column_count": table.column_count,
                    "cells": []
                }

                for cell in table.cells:
                    table_data["cells"].append({
                        "row_index": cell.row_index,
                        "column_index": cell.column_index,
                        "content": cell.content,
                        "kind": cell.kind if hasattr(cell, 'kind') else None
                    })

                ocr_data["tables"].append(table_data)

        # Extract paragraphs
        if result.paragraphs:
            for paragraph in result.paragraphs:
                ocr_data["paragraphs"].append({
                    "content": paragraph.content,
                    "role": paragraph.role if hasattr(paragraph, 'role') else None
                })

        # Extract styles
        if result.styles:
            for style in result.styles:
                ocr_data["styles"].append({
                    "is_handwritten": style.is_handwritten,
                    "confidence": style.confidence if hasattr(style, 'confidence') else None
                })

        print(f"  ✓ OCR completed - Found {len(ocr_data['pages'])} page(s), {len(ocr_data['tables'])} table(s)")
        return ocr_data

    def process_excel_to_json(self, excel_path: str, output_path: str = None, use_ocr: bool = False) -> str:
        """
        Process Excel file and save as JSON

        Args:
            excel_path: Path to Excel file
            output_path: Path for output JSON file
            use_ocr: Whether to use Azure OCR (default: False, uses direct Excel reading)

        Returns:
            Path to output JSON file
        """
        # Determine output path
        if output_path is None:
            excel_file = Path(excel_path)
            output_path = excel_file.parent / f"{excel_file.stem}_extracted.json"
        else:
            output_path = Path(output_path)

        # Create output directory if needed
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Process based on method
        if use_ocr:
            # Use Azure OCR
            result_data = {
                "extraction_method": "azure_ocr",
                "source_file": str(excel_path),
                "excel_structure": self.extract_excel_structure(excel_path),
                "ocr_results": self.ocr_excel_with_azure(excel_path)
            }
        else:
            # Direct Excel extraction
            result_data = {
                "extraction_method": "direct_excel_read",
                "source_file": str(excel_path),
                "excel_structure": self.extract_excel_structure(excel_path)
            }

        # Save to JSON
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Results saved to: {output_path}")
        return str(output_path)


def process_all_excel_files(
    input_folder: str,
    output_folder: str,
    endpoint: str = None,
    api_key: str = None,
    use_ocr: bool = False
):
    """
    Process all Excel files in a folder

    Args:
        input_folder: Folder containing Excel files
        output_folder: Folder for output JSON files
        endpoint: Azure Document Intelligence endpoint
        api_key: Azure Document Intelligence API key
        use_ocr: Whether to use Azure OCR
    """
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    # Find all Excel files
    excel_files = list(input_path.glob("*.xlsx")) + list(input_path.glob("*.xls"))

    if not excel_files:
        print(f"No Excel files found in {input_folder}")
        return

    print(f"\nFound {len(excel_files)} Excel file(s) to process")
    print(f"Extraction method: {'Azure OCR' if use_ocr else 'Direct Excel Read'}")

    # Initialize extractor
    if use_ocr:
        if not endpoint or not api_key:
            print("ERROR: Azure endpoint and API key required for OCR")
            print("Set AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT and AZURE_DOCUMENT_INTELLIGENCE_KEY environment variables")
            return

        extractor = AzureOCRExcelExtractor(endpoint, api_key)
    else:
        extractor = AzureOCRExcelExtractor("", "")  # Dummy values for non-OCR mode

    # Process each Excel file
    for excel_file in excel_files:
        try:
            print(f"\n{'='*60}")
            output_json = output_path / f"{excel_file.stem}_extracted.json"
            extractor.process_excel_to_json(str(excel_file), str(output_json), use_ocr=use_ocr)
        except Exception as e:
            print(f"\n✗ Error processing {excel_file}: {str(e)}")
            import traceback
            traceback.print_exc()
            continue

    print(f"\n{'='*60}")
    print("Processing complete!")
    print(f"{'='*60}")


if __name__ == "__main__":
    # Get Azure credentials from environment variables
    azure_endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
    azure_api_key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")

    # Default folders
    input_folder = "input"
    output_folder = "output"
    use_ocr = False

    # Parse command line arguments
    if len(sys.argv) > 1:
        input_folder = sys.argv[1]
    if len(sys.argv) > 2:
        output_folder = sys.argv[2]
    if len(sys.argv) > 3:
        use_ocr = sys.argv[3].lower() in ['true', '1', 'yes', 'ocr']

    print("Azure OCR Excel Extraction Pipeline")
    print("="*60)
    print(f"Input folder: {input_folder}")
    print(f"Output folder: {output_folder}")
    print(f"Use Azure OCR: {use_ocr}")

    if use_ocr and (not azure_endpoint or not azure_api_key):
        print("\nWARNING: Azure OCR requested but credentials not found!")
        print("Please set environment variables:")
        print("  export AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT='your-endpoint'")
        print("  export AZURE_DOCUMENT_INTELLIGENCE_KEY='your-api-key'")
        print("\nFalling back to direct Excel reading...")
        use_ocr = False

    print("="*60)

    process_all_excel_files(
        input_folder,
        output_folder,
        azure_endpoint,
        azure_api_key,
        use_ocr
    )
