import os
import json
from pathlib import Path

from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from dotenv import load_dotenv, find_dotenv


def create_client() -> DocumentIntelligenceClient:
    """Create Azure Document Intelligence client from environment variables."""
    load_dotenv(find_dotenv())

    endpoint = os.environ.get("DOCUMENTINTELLIGENCE_ENDPOINT")
    key = os.environ.get("DOCUMENTINTELLIGENCE_API_KEY")

    if not endpoint or not key:
        raise ValueError(
            "Please set DOCUMENTINTELLIGENCE_ENDPOINT and DOCUMENTINTELLIGENCE_API_KEY "
            "in your environment or .env file."
        )

    client = DocumentIntelligenceClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(key),
    )
    return client


def analyze_excel_with_azure(client: DocumentIntelligenceClient, excel_path: str) -> dict:
    """
    Send Excel file to Azure Document Intelligence and return raw result object as dict-like data.
    Uses the 'prebuilt-layout' model so we can get tables.
    """
    excel_path = Path(excel_path)
    print(f"\nAnalyzing Excel with Azure Document Intelligence: {excel_path}")

    with open(excel_path, "rb") as f:
        file_bytes = f.read()

    # You can try "prebuilt-document" also, but layout is great for tables
    poller = client.begin_analyze_document(
        "prebuilt-layout",
        body=file_bytes,
    )
    result = poller.result()

    # Build a simplified data structure
    data = {
        "file_name": excel_path.name,
        "model_id": result.model_id,
        "pages": [],
        "tables": [],
    }

    # Pages and lines
    for page in result.pages:
        page_data = {
            "page_number": page.page_number,
            "width": page.width,
            "height": page.height,
            "unit": page.unit,
            "lines": [],
        }

        if page.lines:
            for line in page.lines:
                page_data["lines"].append(line.content)

        data["pages"].append(page_data)

    # Tables
    if result.tables:
        for t_idx, table in enumerate(result.tables):
            table_data = {
                "table_index": t_idx,
                "row_count": table.row_count,
                "column_count": table.column_count,
                "cells": [],
            }

            # Build a 2D grid for the table
            grid = [[None for _ in range(table.column_count)] for _ in range(table.row_count)]
            for cell in table.cells:
                grid[cell.row_index][cell.column_index] = cell.content

            # Optional: first row as headers
            headers = grid[0] if grid else []
            rows = []

            for r_idx, row in enumerate(grid):
                row_entry = {
                    "row_index": r_idx,
                    "values": row,
                }

                if r_idx > 0 and headers:
                    # Build key-value dict using headers
                    row_entry["as_object"] = {}
                    for c_idx, header in enumerate(headers):
                        if header and c_idx < len(row):
                            row_entry["as_object"][header] = row[c_idx]

                rows.append(row_entry)

            table_data["rows"] = rows
            table_data["headers"] = headers
            data["tables"].append(table_data)

    return data


def save_json(data: dict, output_path: str) -> str:
    """Save the given dict as JSON to the specified path."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n✓ JSON saved to: {output_path}")
    return str(output_path)


def excel_to_json(excel_path: str, output_json: str = None) -> str:
    """High level function: Excel → Azure Document Intelligence → JSON."""
    client = create_client()
    excel_path = Path(excel_path)

    if output_json is None:
        output_json = excel_path.with_suffix(".json")

    result_data = analyze_excel_with_azure(client, str(excel_path))
    return save_json(result_data, str(output_json))


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python excel_to_json_azure.py <excel_file_path> [output_json_path]")
        sys.exit(1)

    excel_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    excel_to_json(excel_file, output_file)
