import os
import numpy as np
import tkinter as tk
from tkinter import filedialog
import glob
import matplotlib.pyplot as plt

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

            # Read the full .rf file as int16
            rf_data = np.fromfile(rf_file_path, dtype=np.int16)
            print(f"File length (samples): {rf_data.size}")

            if rf_data.size < 38:
                print(f"Warning: File {base_name} is too short to contain a valid header. Skipping.")
                continue

            header = rf_data[:38]
            print("Header (first 10):", header[:10])

            # Depth (samples per line)
            depth = int(header[6])
            print(f"Depth from header: {depth}")

            # Scanlines (could be in header, but you set it manually)
            scanlines = 128
            print(f"Assumed number of scanlines: {scanlines}")

            rf_signal_data = rf_data[38:]
            expected_elements = depth * scanlines

            if rf_signal_data.size < expected_elements:
                print(f"Not enough data in {base_name} to reshape. "
                      f"Expected {expected_elements} elements, found {rf_signal_data.size}. Skipping.")
                continue

            rf_signal_data_to_reshape = rf_signal_data[:expected_elements]

            # Try both reshaping orders
            try:
                rf_data_2d_F = rf_signal_data_to_reshape.reshape((depth, scanlines), order='F')
                rf_data_2d_C = rf_signal_data_to_reshape.reshape((depth, scanlines), order='C')
            except ValueError as e:
                print(f"Error reshaping data for {base_name}: {e}. Skipping.")
                print(f"Data length: {rf_signal_data_to_reshape.size}, Target shape: ({depth}, {scanlines})")
                continue

            print('rf_data_2d_F shape:', rf_data_2d_F.shape)
            print('rf_data_2d_C shape:', rf_data_2d_C.shape)
            print('First 10 values of first row (F):', rf_data_2d_F[0][:10])
            print('First 10 values of first column (F):', rf_data_2d_F[:,0][:10])

            # Plot both axes for visual check (uncomment if needed)
            # plt.figure()
            # plt.plot(rf_data_2d_F[0])
            # plt.title('First row (F-order)')
            # plt.show()
            # plt.figure()
            # plt.plot(rf_data_2d_F[:,0])
            # plt.title('First column (F-order)')
            # plt.show()

            # Save both versions for testing in H-scan pipeline
            np.save(os.path.join(folder_path, f"{file_name_no_ext}_F.npy"), rf_data_2d_F)
            np.save(os.path.join(folder_path, f"{file_name_no_ext}_C.npy"), rf_data_2d_C)
            print(f"Saved: {file_name_no_ext}_F.npy and {file_name_no_ext}_C.npy")

        except FileNotFoundError:
            print(f"Error: File not found at {rf_file_path}. Skipping.")
        except Exception as e:
            print(f"An unexpected error occurred while processing {rf_file_path}: {e}. Skipping.")

    print('\nConversion complete!')

if __name__ == '__main__':
    convert_rf_to_numpy()
