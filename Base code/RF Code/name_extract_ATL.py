import os
from openpyxl import Workbook

def extract_unique_bmp_names():
    """
    Scans the current directory for BMP files, extracts the first 6 characters
    of their filenames, and saves the unique names to an Excel file.
    """
    # Get the path of the current directory where the script is located
    current_directory = r'H:\Download DATA frokm KA\Breast Data (ATL Study)\B-scans\Yale_Extracted'
    
    # A set is used to automatically store only unique values
    unique_codes = set()

    print(f"Scanning for .bmp files in: {current_directory}")

    # Loop through all files in the current directory
    for filename in os.listdir(current_directory):
        # Check if the file is a BMP image
        if filename.lower().endswith('.tif'):
            # Check if the filename is long enough
            if len(filename) >= 6:
                # Extract the first 6 characters of the filename
                code = filename[:6]
                unique_codes.add(code)
            else:
                print(f"Skipping file with short name: {filename}")

    # Check if any unique codes were found
    if not unique_codes:
        print("No .bmp files found or no codes could be extracted.")
        return

    print(f"Found {len(unique_codes)} unique codes. Preparing to write to Excel...")

    # --- Create and save the Excel file ---

    # Create a new Excel workbook and select the active sheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Unique Codes"

    # Add a header to the first column
    ws['A1'] = 'Extracted Codes'

    # Write the unique codes from the set into the Excel sheet, starting from the second row
    for index, code in enumerate(sorted(list(unique_codes)), start=2):
        ws[f'A{index}'] = code

    # Define the output Excel filename
    output_filename = 'extracted_codes.xlsx'
    output_path = os.path.join(current_directory, output_filename)

    try:
        # Save the workbook to the same directory
        wb.save(output_path)
        print(f"Successfully saved unique codes to: {output_path} ✅")
    except Exception as e:
        print(f"Error saving Excel file: {e} ❌")


if __name__ == "__main__":
    extract_unique_bmp_names()