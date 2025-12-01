import os
import tkinter as tk
from tkinter import filedialog
from docx import Document
import re

def select_folder(title):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title=title)

def extract_info(docx_path):
    try:
        doc = Document(docx_path)
        # Collect all lines from paragraphs and tables
        lines = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        lines.append(cell_text)
        full_text = "\n".join(lines)

        # ID extraction
        id_match = re.search(r'ID\.? No\s*[:：]?\s*([A-Za-z0-9 ]+)', full_text, re.IGNORECASE)
        id_no = id_match.group(1).replace(' ', '') if id_match else None  # e.g., M757464

        # Patient Name
        name_match = re.search(r'Patient Name\s*[:：]?\s*([A-Za-z .]+)', full_text, re.IGNORECASE)
        name = name_match.group(1).strip().replace('  ', ' ') if name_match else None

        # Age: only years, before "y(s)"
        age_match = re.search(r'Age\s*[:：]?\s*(\d{1,3})\s*y', full_text, re.IGNORECASE)
        age = age_match.group(1) if age_match else None

        # Final check: remove forbidden characters
        if name:
            name = re.sub(r'[\\/:*?"<>|]', '_', name)
        return name, age, id_no
    except Exception as e:
        print(f"Error reading {docx_path}: {e}")
        return None, None, None

def main():
    print("Select the folder containing docx files to rename.")
    folder = select_folder("Select Folder")
    if not folder:
        print("No folder selected. Exiting.")
        return

    for filename in os.listdir(folder):
        if filename.lower().endswith('.docx'):
            docx_path = os.path.join(folder, filename)
            name, age, id_no = extract_info(docx_path)
            if name and age and id_no:
                new_filename = f"{name}_{age}_{id_no}.docx"
                new_path = os.path.join(folder, new_filename)
                # Don't overwrite existing files
                if os.path.abspath(docx_path) != os.path.abspath(new_path):
                    try:
                        os.rename(docx_path, new_path)
                        print(f"Renamed: {filename} -> {new_filename}")
                    except Exception as e:
                        print(f"Failed to rename {filename}: {e}")
            else:
                print(f"Could not extract all info from {filename}")

if __name__ == "__main__":
    main()
