import os
import numpy as np
import glob

def extract_11th_frame_to_npy(folder):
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
            total_frames = (rf_data.size - 38) // frame_size + 1
            if total_frames < 11:
                print(f"{base_name}: Fewer than 11 frames ({total_frames}). Skipping.")
                continue
            # Calculate 11th frame index
            data_start = 38 + (11 - 1) * frame_size
            data_end = data_start + frame_size
            frame11_data = rf_data[data_start:data_end]
            if frame11_data.size != frame_size:
                print(f"{base_name}: Frame 11 data size mismatch. Skipping.")
                continue
            # Reshape with Fortran order (usual for these files)
            frame11_2d = frame11_data.reshape((depth, scanlines), order='F')
            npy_file = os.path.join(folder, f"{base_name}_frame11.npy")
            np.save(npy_file, frame11_2d)
            print(f"{base_name}: Saved frame 11 to {npy_file}")
        except Exception as e:
            print(f"{base_name}: Error processing file: {e}")

if __name__ == '__main__':
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    folder_selected = filedialog.askdirectory(title="Select folder containing .rf files")
    if folder_selected:
        extract_11th_frame_to_npy(folder_selected)
    else:
        print("No folder selected.")
# This script extracts the 11th frame from .rf files in a selected folder and saves it as a .npy file.
# It uses the first 38 bytes as a header, reads the scanlines and depth from it, and processes each file accordingly.
# If the file has fewer than 11 frames or if the frame data size is incorrect, it skips that file.
# The extracted frame is saved in Fortran order, which is typical for these types of files.