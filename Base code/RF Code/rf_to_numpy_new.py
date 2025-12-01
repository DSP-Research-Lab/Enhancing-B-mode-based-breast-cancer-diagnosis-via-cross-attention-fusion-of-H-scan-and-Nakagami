import os
import numpy as np
import tkinter as tk
from tkinter import filedialog
import glob

def convert_rf_to_numpy():
    root = tk.Tk()
    root.withdraw()  
    folder_path = filedialog.askdirectory(title='Select Folder Containing .rf Files')

    if not folder_path:
        print("No folder selected. Exiting.")
        return

    print(f"Selected folder: {folder_path}")


    rf_files_paths = glob.glob(os.path.join(folder_path, '*.rf'))

    if not rf_files_paths:
        print(f"No .rf files found in {folder_path}.")
        return

    for rf_file_path in rf_files_paths:
        try:
            base_name = os.path.basename(rf_file_path)
            file_name_no_ext, _ = os.path.splitext(base_name)
            print(f"\nProcessing file: {base_name}")
            rf_data = np.fromfile(rf_file_path, dtype=np.int16)
            if rf_data.size < 38:
                print(f"Warning: File {base_name} is too short to contain a valid header. Skipping.")
                continue
            header = rf_data[:38]
            depth = int(header[6]) 
            print(f"Original depth: {depth}")
            if depth <= 0:
                print(f"Warning: Invalid depth ({depth}) extracted from {base_name}. Skipping.")
                continue
            rf_signal_data = rf_data[38:]
            scanlines = 128  
            expected_elements = depth * scanlines
            if rf_signal_data.size < expected_elements:
                print(f"Warning: Not enough data in {base_name} to reshape. "
                      f"Expected {expected_elements} elements, found {rf_signal_data.size}. Skipping.")
                continue
            rf_signal_data_to_reshape = rf_signal_data[:expected_elements]
            try:
                rf_data_2d = rf_signal_data_to_reshape.reshape((depth, scanlines), order='F')
            except ValueError as e:
                print(f"Error reshaping data for {base_name}: {e}. Skipping.")
                print(f"Data length: {rf_signal_data_to_reshape.size}, Target shape: ({depth}, {scanlines})")
                continue
            npy_file_name = f"{file_name_no_ext}_org.npy"
            npy_file_path = os.path.join(folder_path, npy_file_name)
            np.save(npy_file_path, rf_data_2d)
            print(f"Saved reshaped data to: {npy_file_path}")
        except FileNotFoundError:
            print(f"Error: File not found at {rf_file_path}. Skipping.")
        except Exception as e:
            print(f"An unexpected error occurred while processing {rf_file_path}: {e}. Skipping.")
            
    print('\nConversion complete!')

if __name__ == '__main__':
    convert_rf_to_numpy()