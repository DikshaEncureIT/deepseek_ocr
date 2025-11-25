"""
Excel to PDF Converter
Converts Excel files to PDF format for OCR processing
"""
import os
import sys
from pathlib import Path
import pandas as pd
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def excel_to_pdf(excel_path, pdf_path):
    """
    Convert Excel file to PDF

    Args:
        excel_path: Path to input Excel file
        pdf_path: Path to output PDF file
    """
    print(f"Converting {excel_path} to PDF...")

    # Read all sheets from Excel file
    excel_file = pd.ExcelFile(excel_path)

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

    # Process each sheet
    for sheet_name in excel_file.sheet_names:
        # Read sheet data
        df = pd.read_excel(excel_path, sheet_name=sheet_name)

        # Add sheet title
        if len(excel_file.sheet_names) > 1:
            sheet_title = Paragraph(f"<b>Sheet: {sheet_name}</b>", styles['Heading2'])
            elements.append(sheet_title)
            elements.append(Spacer(1, 12))

        # Convert dataframe to list of lists for table
        data = []

        # Add headers
        headers = df.columns.tolist()
        data.append(headers)

        # Add data rows
        for _, row in df.iterrows():
            data.append([str(val) if pd.notna(val) else '' for val in row])

        # Create table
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
            elements.append(Spacer(1, 20))

    # Build PDF
    doc.build(elements)
    print(f"PDF created successfully: {pdf_path}")
    return pdf_path


def convert_all_excel_in_folder(input_folder, output_folder):
    """
    Convert all Excel files in input folder to PDFs

    Args:
        input_folder: Path to folder containing Excel files
        output_folder: Path to folder for output PDFs

    Returns:
        List of generated PDF paths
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

    pdf_files = []
    for excel_file in excel_files:
        try:
            # Generate PDF filename
            pdf_filename = excel_file.stem + '.pdf'
            pdf_path = output_path / pdf_filename

            # Convert to PDF
            excel_to_pdf(str(excel_file), str(pdf_path))
            pdf_files.append(str(pdf_path))

        except Exception as e:
            print(f"Error converting {excel_file}: {str(e)}")
            continue

    return pdf_files


if __name__ == "__main__":
    # Default folders
    input_folder = "input"
    output_folder = "output"

    # Allow command line arguments
    if len(sys.argv) > 1:
        input_folder = sys.argv[1]
    if len(sys.argv) > 2:
        output_folder = sys.argv[2]

    print(f"Converting Excel files from {input_folder} to PDFs in {output_folder}...")
    pdf_files = convert_all_excel_in_folder(input_folder, output_folder)

    if pdf_files:
        print(f"\nSuccessfully converted {len(pdf_files)} file(s):")
        for pdf in pdf_files:
            print(f"  - {pdf}")
    else:
        print("\nNo files were converted.")
