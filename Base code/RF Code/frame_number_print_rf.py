import os
import numpy as np
import glob

def print_frame_counts(folder):
    rf_files = glob.glob(os.path.join(folder, '*.rf'))
    print(f"Found {len(rf_files)} .rf files in {folder}")

    for rf_file in rf_files:
        try:
            base_name = os.path.splitext(os.path.basename(rf_file))[0]
            rf_data = np.fromfile(rf_file, dtype=np.int16)
            if rf_data.size < 38:
                print(f"{base_name}: File too small for header. Skipping.")
                continue
            header = rf_data[:38]
            scanlines = int(header[4])
            depth = int(header[6])
            frame_size = scanlines * depth
            # Number of frames = floor division of remaining data by frame size
            num_frames = (rf_data.size - 38) // frame_size
            print(f"{base_name}: Number of frames = {num_frames}")
        except Exception as e:
            print(f"{base_name}: Error processing file: {e}")

if __name__ == '__main__':
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    folder_selected = filedialog.askdirectory(title="Select folder containing .rf files")
    if folder_selected:
        print_frame_counts(folder_selected)
    else:
        print("No folder selected.")
