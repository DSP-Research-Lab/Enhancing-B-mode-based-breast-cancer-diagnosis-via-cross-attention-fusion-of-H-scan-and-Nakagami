import os
from docx import Document

def has_birads5_report(subfolder_path):
    """Returns True if any .docx file in subfolder contains 'Category: BI-RADS-6'."""
    for file in os.listdir(subfolder_path):
        if file.lower().endswith('.docx'):
            file_path = os.path.join(subfolder_path, file)
            try:
                doc = Document(file_path)
                for para in doc.paragraphs:
                    if para.text.strip() == "Category: BI-RADS-1":
                        return True
            except Exception as e:
                print(f"Could not read {file_path}: {e}")
    return False

def print_birads5_subfolders(parent_folder):
    """Prints subfolder names containing a BI-RADS-5 report."""
    for subfolder in os.listdir(parent_folder):
        subfolder_path = os.path.join(parent_folder, subfolder)
        if os.path.isdir(subfolder_path):
            if has_birads5_report(subfolder_path):
                print(subfolder)

# Usage
parent_folder = r'N:\ULTRASOUND_PARENT_FOLDER'  # <-- Change this to your folder
print_birads5_subfolders(parent_folder)
