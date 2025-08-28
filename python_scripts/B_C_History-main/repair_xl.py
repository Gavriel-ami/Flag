import openpyxl
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
import os

def append_data_to_sheet(file_path, data):
    try:
        workbook = load_workbook(file_path)
        sheet = workbook.active
        
        max_row_before = sheet.max_row
        
        for row in data:
            sheet.append(row)
        
        workbook.save(file_path)
        
        max_row_after = sheet.max_row
        print(f"Data appended successfully to {file_path}")
        print(f"Rows before: {max_row_before}, Rows after: {max_row_after}")
        
    except Exception as e:
        print(f"Failed to append data to {file_path}: {e}")


def main():
    try:
        # Define paths
        base_path = r'C:\projects\AMI WE WORK HERE'
        batch_history_file = os.path.join(base_path, 'Batch_Control_History.xlsx')
        
        # Data to append
        new_data = [
            ['New Value 1', 'New Value 2'],
            ['Another Value 1', 'Another Value 2']
        ]
        
        # Append data to the sheet
        append_data_to_sheet(batch_history_file, new_data)
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
