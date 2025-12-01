import os
import shutil

def find_and_copy_rf_files(source_folder, destination_folder, size_threshold_kb=1000):
    """
    Function to search for .rf files larger than size_threshold_kb in the source folder
    and copy them to the destination folder.
    
    Parameters:
        source_folder (str): Path to the source directory to search for .rf files.
        destination_folder (str): Path to the destination directory where .rf files will be copied.
        size_threshold_kb (int): Size threshold in KB to filter files. Default is 1000 KB.
    """
    # Check if destination folder exists, if not create it
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)

    # Walk through the source directory recursively
    for dirpath, dirnames, filenames in os.walk(source_folder):
        for filename in filenames:
            # Check if the file has a .rf extension
            if filename.endswith(".rf"):
                # Get the full file path
                file_path = os.path.join(dirpath, filename)
                
                # Get the size of the file
                file_size_kb = os.path.getsize(file_path) / 1024  # Size in KB
                
                # If the file size is greater than the threshold, copy it
                if file_size_kb > size_threshold_kb:
                    # Define the destination path
                    destination_path = os.path.join(destination_folder, filename)
                    
                    # Copy the file to the destination folder
                    shutil.copy(file_path, destination_path)
                    print(f"Copied: {file_path} to {destination_path}")

# Example usage
source_folder = r'N:\BMC Data ID 304-368'  # Replace with your source folder path
destination_folder = r'N:\RF-Videos'  # Replace with your destination folder path

find_and_copy_rf_files(source_folder, destination_folder)
