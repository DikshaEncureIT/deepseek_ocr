# Install the LandingAI ADE SDK by
# pip install landingai-ade

import os
import json
import re
from pathlib import Path
from html.parser import HTMLParser

from landingai_ade import LandingAIADE

class ImprovedTableHTMLParser(HTMLParser):
    """
    Improved HTML parser that extracts ALL cell data from tables.
    """
    def __init__(self):
        super().__init__()
        self.tables = []
        self.current_table = []
        self.current_row = []
        self.current_cell = []
        self.in_table = False
        self.in_row = False
        self.in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.in_table = True
            self.current_table = []
        elif tag == 'tr' and self.in_table:
            self.in_row = True
            self.current_row = []
        elif tag in ['td', 'th'] and self.in_row:
            self.in_cell = True
            self.current_cell = []

    def handle_endtag(self, tag):
        if tag == 'table':
            if self.current_table:
                # Process the complete table
                processed_table = self.process_table(self.current_table)
                if processed_table:
                    self.tables.append(processed_table)
            self.in_table = False
            self.current_table = []
        elif tag == 'tr' and self.in_row:
            if self.current_row:
                self.current_table.append(self.current_row)
            self.in_row = False
            self.current_row = []
        elif tag in ['td', 'th'] and self.in_cell:
            cell_text = ''.join(self.current_cell).strip()
            self.current_row.append(cell_text)
            self.in_cell = False
            self.current_cell = []

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell.append(data)

    def process_table(self, raw_table):
        """
        Process raw table data intelligently.
        Strategy:
        1. Use first row as headers
        2. For each subsequent row, create a dict mapping column to value
        3. Handle empty column headers by using position names
        """
        if not raw_table or len(raw_table) < 2:
            return None

        # Get headers from first row
        headers = raw_table[0]

        # Find the maximum number of columns
        max_cols = max(len(row) for row in raw_table)

        # Ensure headers list has enough entries
        while len(headers) < max_cols:
            headers.append("")

        # Create meaningful column names for empty headers
        column_names = []
        for i, header in enumerate(headers):
            if header and header.strip():
                column_names.append(header.strip())
            else:
                column_names.append(f"Column_{i+1}")

        # Process data rows
        data_rows = []
        for row in raw_table[1:]:  # Skip header row
            # Pad row to match column count
            while len(row) < len(column_names):
                row.append("")

            # Create row dictionary
            row_dict = {}
            for col_name, value in zip(column_names, row):
                row_dict[col_name] = value

            data_rows.append(row_dict)

        return {
            "headers": column_names,
            "data": data_rows,
            "row_count": len(data_rows)
        }

def parse_html_tables_to_json(html_text):
    """
    Parse HTML tables and convert to JSON format.
    """
    parser = ImprovedTableHTMLParser()
    parser.feed(html_text)
    return parser.tables

def parse_markdown_tables_to_json(markdown_text):
    """
    Parse markdown tables from the response and convert to JSON format.
    Extracts tables with headers and rows, converting them to key-value pairs.
    """
    tables = []
    lines = markdown_text.split('\n')

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Check if line is a table header (contains pipes)
        if '|' in line and line.startswith('|'):
            # Found potential table
            headers = [h.strip() for h in line.split('|')[1:-1]]

            # Skip separator line (e.g., |---|---|)
            if i + 1 < len(lines) and re.match(r'\|[\s\-:|]+\|', lines[i + 1]):
                i += 2

                # Extract table rows
                table_data = []
                while i < len(lines):
                    row_line = lines[i].strip()

                    # Check if still part of table
                    if not row_line.startswith('|') or not '|' in row_line:
                        break

                    # Parse row values
                    values = [v.strip() for v in row_line.split('|')[1:-1]]

                    # Create key-value dictionary for this row
                    if len(values) == len(headers):
                        row_dict = {}
                        for header, value in zip(headers, values):
                            row_dict[header] = value
                        table_data.append(row_dict)

                    i += 1

                if table_data:
                    tables.append({
                        "headers": headers,
                        "data": table_data,
                        "row_count": len(table_data)
                    })
                continue

        i += 1

    return tables

def extract_tables(response_text):
    """
    Auto-detect format and extract tables from either HTML or Markdown.
    """
    # Check if response contains HTML tables
    if '<table' in response_text and '<tr' in response_text:
        print("Detected HTML format, parsing HTML tables...")
        return parse_html_tables_to_json(response_text)
    # Check if response contains Markdown tables
    elif '|' in response_text and any(line.strip().startswith('|') for line in response_text.split('\n')):
        print("Detected Markdown format, parsing Markdown tables...")
        return parse_markdown_tables_to_json(response_text)
    else:
        print("No tables detected in response")
        return []

# Use with the SDK
client = LandingAIADE(
  # Put your API key in the environment variable VISION_AGENT_API_KEY
  apikey="MDVoc3RnNGQ0Nm9rdjhkN2Qya2MxOnZkcTlQZnJQUnNJM3VXeHAwRWI3cGpRR29XMm00U0Qw",
)

parse_response = client.parse(
  document=Path("/home/diksha-encureitlp43/Documents/EncureIT/deepseekocr/input/ocr3.xlsx"),
  model="dpt-2",
)

print("=" * 80)
print("RAW RESPONSE OUTPUT:")
print("=" * 80)

# Check what attributes are available in parse_response
response_text = ""
if hasattr(parse_response, 'markdown'):
    print("Using markdown attribute")
    response_text = parse_response.markdown
elif hasattr(parse_response, 'html'):
    print("Using html attribute")
    response_text = parse_response.html
elif hasattr(parse_response, 'text'):
    print("Using text attribute")
    response_text = parse_response.text
else:
    print("Response attributes:", dir(parse_response))
    response_text = str(parse_response)

print(response_text[:2000])  # Print first 2000 chars to avoid too much output
print("\n" + "=" * 80)
print("EXTRACTED TABLES AS JSON:")
print("=" * 80)

# Extract tables using auto-detect function
tables_json = extract_tables(response_text)

# Pretty print the JSON output
print(json.dumps(tables_json, indent=2, ensure_ascii=False))

# Save to JSON file
output_file = "tables_improved_ocr3.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(tables_json, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print(f"Tables saved to: {output_file}")
print(f"Total tables extracted: {len(tables_json)}")
for idx, table in enumerate(tables_json, 1):
    print(f"  Table {idx}: {table['row_count']} rows, Headers: {', '.join(table['headers'])}")
