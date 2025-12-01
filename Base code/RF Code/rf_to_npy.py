import os
import numpy as np
import tkinter as tk
from tkinter import filedialog

root = tk.Tk()
root.withdraw()
folder_path = filedialog.askdirectory(title='Select Folder Containing .rf Files')

rf_files = [f for f in os.listdir(folder_path) if f.endswith('.rf')]

for rf_file in rf_files:
    file_name = os.path.splitext(rf_file)[0]
    rf_file_path = os.path.join(folder_path, rf_file)
    
    # Read binary data as int16
    rf_data = np.fromfile(rf_file_path, dtype=np.int16)
    
    # Header extraction
    header = rf_data[:38]
    depth = int(header[6])  # 7th element (Python is 0-based index)
    scanline = 128

    # Extract RF data and reshape (slice to correct size!)
    rf_data = rf_data[38:]
    if rf_data.size < depth*scanline:
        print(f"Warning: Not enough data to reshape. Needed: {depth*scanline}, got: {rf_data.size}")
        continue
    rf_data_2d = rf_data[:depth*scanline].reshape((depth, scanline))
    
    # Save as .npy file
    npy_file_path = os.path.join(folder_path, f"{file_name}.npy")
    np.save(npy_file_path, rf_data_2d)

print("Conversion complete!")
