"""
Excel to PDF Converter - Optimized for OCR
Converts Excel files to PDF format with enhanced formatting for better OCR accuracy
"""
import os
import sys
from pathlib import Path
import pandas as pd
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def excel_to_pdf(excel_path, pdf_path, optimize_for_ocr=True):
    """
    Convert Excel file to PDF with OCR optimization

    Args:
        excel_path: Path to input Excel file
        pdf_path: Path to output PDF file
        optimize_for_ocr: Whether to optimize PDF for OCR (larger fonts, better spacing)
    """
    print(f"Converting {excel_path} to PDF (OCR optimized: {optimize_for_ocr})...")

    # Read all sheets from Excel file
    excel_file = pd.ExcelFile(excel_path)

    # Store sheet data for JSON metadata
    sheets_data = {}

    # Determine if we need landscape orientation based on column count
    first_sheet = pd.read_excel(excel_path, sheet_name=excel_file.sheet_names[0])
    use_landscape = len(first_sheet.columns) > 6

    pagesize = landscape(A4) if use_landscape else A4

    # Create PDF document with OCR-friendly settings
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=pagesize,
        rightMargin=40 if optimize_for_ocr else 30,
        leftMargin=40 if optimize_for_ocr else 30,
        topMargin=40 if optimize_for_ocr else 30,
        bottomMargin=40 if optimize_for_ocr else 30
    )

    elements = []
    styles = getSampleStyleSheet()

    # Create custom styles for better OCR
    if optimize_for_ocr:
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.black
        )
        sheet_title_style = ParagraphStyle(
            'SheetTitle',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=15,
            spaceBefore=10,
            textColor=colors.black
        )
    else:
        title_style = styles['Heading1']
        sheet_title_style = styles['Heading2']

    # Add document title
    doc_title = Path(excel_path).stem
    elements.append(Paragraph(f"<b>{doc_title}</b>", title_style))
    elements.append(Spacer(1, 20))

    # Process each sheet
    for sheet_idx, sheet_name in enumerate(excel_file.sheet_names):
        # Read sheet data
        df = pd.read_excel(excel_path, sheet_name=sheet_name)

        # Store sheet data for metadata
        sheets_data[sheet_name] = {
            'rows': len(df),
            'columns': len(df.columns),
            'column_names': df.columns.tolist()
        }

        # Add sheet title
        if len(excel_file.sheet_names) > 1:
            sheet_title = Paragraph(f"<b>Sheet: {sheet_name}</b>", sheet_title_style)
            elements.append(sheet_title)
            elements.append(Spacer(1, 15))

        # Convert dataframe to list of lists for table
        data = []

        # Add headers with better formatting
        headers = [str(col) for col in df.columns.tolist()]
        data.append(headers)

        # Add data rows with proper handling of different data types
        for _, row in df.iterrows():
            row_data = []
            for val in row:
                if pd.notna(val):
                    # Format numbers and dates properly
                    if isinstance(val, (int, float)):
                        row_data.append(str(val))
                    else:
                        row_data.append(str(val))
                else:
                    row_data.append('')
            data.append(row_data)

        # Create table with OCR-optimized settings
        if data:
            # Calculate column widths dynamically
            available_width = pagesize[0] - 80  # Page width minus margins
            num_cols = len(data[0])

            # Calculate column widths based on content length
            col_widths = []
            for col_idx in range(num_cols):
                max_len = max(len(str(data[row_idx][col_idx])) for row_idx in range(len(data)))
                col_widths.append(min(max_len * 7, available_width / num_cols))

            # Normalize column widths to fit page
            total_width = sum(col_widths)
            if total_width > available_width:
                col_widths = [w * available_width / total_width for w in col_widths]

            table = Table(data, colWidths=col_widths, repeatRows=1)

            # Enhanced table styling for better OCR
            table_style = [
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11 if optimize_for_ocr else 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 14 if optimize_for_ocr else 12),
                ('TOPPADDING', (0, 0), (-1, 0), 14 if optimize_for_ocr else 12),

                # Data rows styling
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10 if optimize_for_ocr else 8),
                ('TOPPADDING', (0, 1), (-1, -1), 10 if optimize_for_ocr else 8),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 10 if optimize_for_ocr else 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),

                # Grid and borders
                ('GRID', (0, 0), (-1, -1), 1.5 if optimize_for_ocr else 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

                # Alternating row colors for better readability
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F0F0')]),
            ]

            table.setStyle(TableStyle(table_style))
            elements.append(table)
            elements.append(Spacer(1, 25 if optimize_for_ocr else 20))

        # Add page break between sheets
        if sheet_idx < len(excel_file.sheet_names) - 1:
            elements.append(PageBreak())

    # Build PDF
    doc.build(elements)
    print(f"PDF created successfully: {pdf_path}")
    print(f"  Sheets processed: {len(excel_file.sheet_names)}")
    print(f"  Page orientation: {'Landscape' if use_landscape else 'Portrait'}")

    return pdf_path, sheets_data


def convert_all_excel_in_folder(input_folder, output_folder, optimize_for_ocr=True):
    """
    Convert all Excel files in input folder to PDFs

    Args:
        input_folder: Path to folder containing Excel files
        output_folder: Path to folder for output PDFs
        optimize_for_ocr: Whether to optimize PDFs for OCR

    Returns:
        Dictionary with PDF paths and metadata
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
        return {'pdf_files': [], 'metadata': {}}

    pdf_files = []
    metadata = {}

    for excel_file in excel_files:
        try:
            # Generate PDF filename
            pdf_filename = excel_file.stem + '.pdf'
            pdf_path = output_path / pdf_filename

            # Convert to PDF with metadata
            pdf_result, sheets_data = excel_to_pdf(
                str(excel_file),
                str(pdf_path),
                optimize_for_ocr=optimize_for_ocr
            )

            pdf_files.append(str(pdf_path))
            metadata[str(pdf_path)] = {
                'source_excel': str(excel_file),
                'sheets': sheets_data
            }

        except Exception as e:
            print(f"Error converting {excel_file}: {str(e)}")
            import traceback
            traceback.print_exc()
            continue

    return {'pdf_files': pdf_files, 'metadata': metadata}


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
    result = convert_all_excel_in_folder(input_folder, output_folder)

    if result['pdf_files']:
        print(f"\nSuccessfully converted {len(result['pdf_files'])} file(s):")
        for pdf in result['pdf_files']:
            print(f"  - {pdf}")
    else:
        print("\nNo files were converted.")
