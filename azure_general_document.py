import os
import json
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient


load_dotenv()

# -----------------------------
# Load credentials from environment variables
# -----------------------------
endpoint = os.environ["DOCUMENTINTELLIGENCE_ENDPOINT"]
key = os.environ["DOCUMENTINTELLIGENCE_API_KEY"]

if not endpoint or not key:
    raise ValueError("❌ Missing endpoint or key in .env file!")

# -----------------------------
# Use local PDF file
# -----------------------------
file_path = "/home/diksha-encureitlp43/Documents/EncureIT/deepseekocr/input/ocr_dummy_excel - Sheet1.pdf"

client = DocumentAnalysisClient(endpoint=endpoint, credential=AzureKeyCredential(key))

with open(file_path, "rb") as f:
    poller = client.begin_analyze_document("prebuilt-document", document=f)
    result = poller.result()

final_output = {
    "key_value_pairs": {},
    "tables": [],
    "paragraphs": [],
}

# -----------------------------
# Extract key-value pairs
# -----------------------------
for kv in result.key_value_pairs:
    if kv.key:
        key_text = kv.key.content.strip()
        value_text = kv.value.content.strip() if kv.value else ""
        final_output["key_value_pairs"][key_text] = value_text

# -----------------------------
# Extract tables
# -----------------------------
for table in result.tables:
    table_dict = {}

    if table.column_count == 2:
        # Treat as key:value table
        for cell in table.cells:
            if cell.column_index == 0:
                value_cell = next(
                    (c for c in table.cells 
                     if c.row_index == cell.row_index and c.column_index == 1),
                    None
                )
                key_text = cell.content.strip()
                value_text = value_cell.content.strip() if value_cell else ""
                table_dict[key_text] = value_text
    else:
        # Multi-column table handling
        headers = {}
        for cell in table.cells:
            if cell.row_index == 0:
                headers[cell.column_index] = cell.content.strip() or f"col_{cell.column_index}"

        rows = []
        for cell in table.cells:
            if cell.row_index == 0:
                continue
            row_index = cell.row_index - 1
            while len(rows) <= row_index:
                rows.append({})
            col_header = headers.get(cell.column_index, f"col_{cell.column_index}")
            rows[row_index][col_header] = cell.content.strip()

        table_dict = rows

    final_output["tables"].append(table_dict)


# -----------------------------
# Extract text paragraphs
# -----------------------------
for para in result.paragraphs:
    final_output["paragraphs"].append(para.content.strip())


# -----------------------------
# Save output
# -----------------------------
print(json.dumps(final_output, indent=2, ensure_ascii=False))

with open("document_output.json", "w", encoding="utf-8") as f:
    json.dump(final_output, f, indent=2, ensure_ascii=False)

print("\nJSON file created: document_output.json")
