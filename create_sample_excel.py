"""
Create a sample Excel file for testing the pipeline
"""
import pandas as pd
from pathlib import Path

def create_sample_excel():
    """Create a sample Excel file with multiple sheets"""

    # Sample data for Sheet 1
    data1 = {
        'Product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones'],
        'Quantity': [10, 50, 30, 15, 25],
        'Price': [899.99, 29.99, 79.99, 299.99, 149.99],
        'Total': [8999.90, 1499.50, 2399.70, 4499.85, 3749.75]
    }
    df1 = pd.DataFrame(data1)

    # Sample data for Sheet 2
    data2 = {
        'Employee': ['John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Williams'],
        'Department': ['IT', 'HR', 'Sales', 'Marketing'],
        'Salary': [75000, 65000, 70000, 68000],
        'Years': [5, 3, 7, 4]
    }
    df2 = pd.DataFrame(data2)

    # Create output directory
    output_dir = Path('input')
    output_dir.mkdir(exist_ok=True)

    # Save to Excel with multiple sheets
    output_file = output_dir / 'sample_data.xlsx'
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df1.to_excel(writer, sheet_name='Inventory', index=False)
        df2.to_excel(writer, sheet_name='Employees', index=False)

    print(f"Sample Excel file created: {output_file}")
    print(f"Sheets: Inventory, Employees")
    return output_file

if __name__ == "__main__":
    create_sample_excel()
