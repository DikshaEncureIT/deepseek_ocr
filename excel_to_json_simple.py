import os
import json
import pandas as pd


def excel_to_json(file_path):
    """
    Convert Excel file to JSON format.
    Extracts all sheets and their data.
    """
    print(f"Reading Excel file: {file_path}")

    # Read all sheets from the Excel file
    excel_file = pd.ExcelFile(file_path)

    output_data = {
        "sheets": []
    }

    for sheet_name in excel_file.sheet_names:
        print(f"\nProcessing sheet: {sheet_name}")

        # Read the sheet into a DataFrame
        df = pd.read_excel(file_path, sheet_name=sheet_name)

        # Convert DataFrame to dictionary format
        sheet_data = {
            "sheet_name": sheet_name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist(),
            "data": df.to_dict(orient='records')  # Each row as a dictionary
        }

        output_data["sheets"].append(sheet_data)

        print(f"  Rows: {len(df)}, Columns: {len(df.columns)}")

    # Save to JSON file
    output_json_path = file_path.replace(".xlsx", "_output.json").replace(".xls", "_output.json")

    with open(output_json_path, "w", encoding="utf-8") as json_file:
        json.dump(output_data, json_file, indent=2, ensure_ascii=False, default=str)

    print(f"\n\nJSON output saved to: {output_json_path}")
    print("DONE")

    return output_json_path


if __name__ == "__main__":
    # Path to your Excel file
    file_path = "/home/diksha-encureitlp43/Documents/EncureIT/deepseekocr/input/ocr_dummy_excel.xlsx"

    excel_to_json(file_path)
