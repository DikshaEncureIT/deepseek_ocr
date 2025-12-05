import os
import json
from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest


def analyze_layout_from_url():
    # Set your endpoint and key from environment variables
    # For how to set them, see PREREQUISITES above.
    endpoint = os.environ["DOCUMENTINTELLIGENCE_ENDPOINT"]
    key = os.environ["DOCUMENTINTELLIGENCE_API_KEY"]

    document_intelligence_client = DocumentIntelligenceClient(
        endpoint=endpoint, credential=AzureKeyCredential(key)
    )

    # Analyze a sample document layout using local file
    file_path = "/home/diksha-encureitlp43/Documents/EncureIT/deepseekocr/input/ocr_dummy_excel - Sheet1.pdf"

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    poller = document_intelligence_client.begin_analyze_document(
        "prebuilt-layout", AnalyzeDocumentRequest(bytes_source=file_bytes)
    )
    result = poller.result()

    # Prepare output dictionary
    output_data = {
        "styles": [],
        "pages": [],
        "tables": []
    }

    # Analyze styles (e.g., whether the document contains handwritten content)
    if result.styles:
        for idx, style in enumerate(result.styles):
            style_info = {
                "index": idx,
                "is_handwritten": style.is_handwritten,
                "content_type": "handwritten" if style.is_handwritten else "no handwritten"
            }
            output_data["styles"].append(style_info)
            print(f"Document contains {style_info['content_type']} content")

    # Analyze pages
    for page in result.pages:
        print(f"----Analyzing layout from page #{page.page_number}----")

        page_data = {
            "page_number": page.page_number,
            "lines": [],
            "selection_marks": []
        }

        # Analyze lines
        if page.lines:
            for line_idx, line in enumerate(page.lines):
                line_data = {
                    "line_index": line_idx,
                    "content": line.content
                }
                page_data["lines"].append(line_data)
                print(f"...Line #{line_idx} has text content '{line.content}'")

        # Analyze selection marks
        if page.selection_marks:
            for selection_mark in page.selection_marks:
                mark_data = {
                    "state": selection_mark.state,
                    "confidence": selection_mark.confidence
                }
                page_data["selection_marks"].append(mark_data)
                print(f"...Selection mark is '{selection_mark.state}' and has a confidence of {selection_mark.confidence}")

        output_data["pages"].append(page_data)

    # Analyze tables
    if result.tables:
        for table_idx, table in enumerate(result.tables):
            print(f"Table #{table_idx} has {table.row_count} rows and {table.column_count} columns")

            table_data = {
                "table_index": table_idx,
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
                print(f"...Cell[{cell.row_index}][{cell.column_index}] has content '{cell.content}'")

            output_data["tables"].append(table_data)

    print("----------------------------------------")

    # Save to JSON file
    output_file = "output/newlayout_analysis_result.json"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    print(f"Results saved to {output_file}")

    return output_data


if __name__ == "__main__":
    from azure.core.exceptions import HttpResponseError
    from dotenv import find_dotenv, load_dotenv

    try:
        load_dotenv(find_dotenv())
        analyze_layout_from_url()
    except HttpResponseError as error:
        # Examples of how to check an HttpResponseError
        if error.error is not None:
            if error.error.code == "InvalidImage":
                print(f"Received an invalid image error: {error.error}")
            elif error.error.code == "InvalidRequest":
                print(f"Received an invalid request error: {error.error}")
            raise
        if "Invalid request".casefold() in error.message.casefold():
            print(f"Uh-oh! Seems there was an invalid request: {error}")
        raise
