"""
Excel to PDF Converter - Separate PDFs per Sheet
Converts each Excel sheet/tab to a separate PDF file
"""
import os
import sys
from pathlib import Path
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def excel_sheet_to_pdf(excel_path, sheet_name, pdf_path):
    """
    Convert a single Excel sheet to PDF

    Args:
        excel_path: Path to input Excel file
        sheet_name: Name of the sheet to convert
        pdf_path: Path to output PDF file
    """
    print(f"Converting sheet '{sheet_name}' to PDF...")

    # Read sheet data
    df = pd.read_excel(excel_path, sheet_name=sheet_name)

    # Create PDF document
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    elements = []
    styles = getSampleStyleSheet()

    # Add sheet title
    sheet_title = Paragraph(f"<b>{sheet_name}</b>", styles['Heading1'])
    elements.append(sheet_title)
    elements.append(Spacer(1, 20))

    # Convert dataframe to list of lists for table
    data = []

    # Add headers
    headers = df.columns.tolist()
    data.append(headers)

    # Add data rows
    for _, row in df.iterrows():
        data.append([str(val) if pd.notna(val) else '' for val in row])

    # Create table if data exists
    if data:
        # Calculate column widths
        available_width = A4[0] - 60  # Page width minus margins
        num_cols = len(data[0])
        col_width = available_width / num_cols

        table = Table(data, colWidths=[col_width] * num_cols)

        # Style the table
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(table)

    # Build PDF
    doc.build(elements)
    print(f"  ✓ PDF created: {pdf_path}")
    return pdf_path


def convert_excel_to_separate_pdfs(excel_path, output_folder):
    """
    Convert each sheet in Excel file to separate PDF

    Args:
        excel_path: Path to input Excel file
        output_folder: Folder to save PDFs

    Returns:
        List of generated PDF paths
    """
    excel_file_path = Path(excel_path)
    output_path = Path(output_folder)

    # Create output folder if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"\nProcessing Excel file: {excel_file_path.name}")
    print("-" * 60)

    # Read Excel file to get all sheet names
    excel_file = pd.ExcelFile(excel_path)
    sheet_names = excel_file.sheet_names

    print(f"Found {len(sheet_names)} sheet(s): {', '.join(sheet_names)}\n")

    pdf_files = []

    # Convert each sheet to separate PDF
    for i, sheet_name in enumerate(sheet_names, 1):
        try:
            # Generate PDF filename
            # Format: original_filename_SheetName.pdf
            base_name = excel_file_path.stem
            safe_sheet_name = sheet_name.replace('/', '_').replace('\\', '_')
            pdf_filename = f"{base_name}_{safe_sheet_name}.pdf"
            pdf_path = output_path / pdf_filename

            print(f"[{i}/{len(sheet_names)}] Sheet: '{sheet_name}'")

            # Convert sheet to PDF
            excel_sheet_to_pdf(str(excel_path), sheet_name, str(pdf_path))
            pdf_files.append(str(pdf_path))

        except Exception as e:
            print(f"  ✗ Error converting sheet '{sheet_name}': {str(e)}")
            continue

    return pdf_files


def convert_all_excel_in_folder(input_folder, output_folder):
    """
    Convert all Excel files in input folder, creating separate PDFs per sheet

    Args:
        input_folder: Path to folder containing Excel files
        output_folder: Path to folder for output PDFs

    Returns:
        List of all generated PDF paths
    """
    input_path = Path(input_folder)
    output_path = Path(output_folder)

    # Create output folder if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)

    # Find all Excel files
    excel_extensions = ['*.xlsx', '*.xls', '*.xlsm']
    excel_files = []
    for ext in excel_extensions:
        excel_files.extend(input_path.glob(ext))

    if not excel_files:
        print(f"No Excel files found in {input_folder}")
        return []

    print(f"=" * 60)
    print(f"Excel to PDF Converter - Separate PDFs per Sheet")
    print(f"=" * 60)
    print(f"\nFound {len(excel_files)} Excel file(s) in {input_folder}/")

    all_pdf_files = []

    for excel_file in excel_files:
        try:
            pdf_files = convert_excel_to_separate_pdfs(str(excel_file), output_folder)
            all_pdf_files.extend(pdf_files)
            print()

        except Exception as e:
            print(f"\n✗ Error processing {excel_file}: {str(e)}\n")
            continue

    return all_pdf_files


if __name__ == "__main__":
    # Default folders
    input_folder = "input"
    output_folder = "output"

    # Allow command line arguments
    if len(sys.argv) > 1:
        input_folder = sys.argv[1]
    if len(sys.argv) > 2:
        output_folder = sys.argv[2]

    print("Starting Excel to PDF conversion...")
    pdf_files = convert_all_excel_in_folder(input_folder, output_folder)

    print("=" * 60)
    if pdf_files:
        print(f"✓ Successfully created {len(pdf_files)} PDF file(s):")
        for pdf in pdf_files:
            print(f"  • {pdf}")
    else:
        print("✗ No PDFs were created.")
    print("=" * 60)
