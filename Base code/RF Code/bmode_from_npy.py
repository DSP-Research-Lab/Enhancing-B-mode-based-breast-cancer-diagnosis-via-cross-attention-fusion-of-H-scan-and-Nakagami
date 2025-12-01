import os
import numpy as np
from scipy.signal import hilbert
import matplotlib.pyplot as plt
import glob

def generate_bmode_images_from_numpy(input_folder_path, output_folder_path):
    if not os.path.exists(output_folder_path):
        try:
            os.makedirs(output_folder_path)
            print(f"Created output folder: {output_folder_path}")
        except OSError as e:
            print(f"Error creating output folder {output_folder_path}: {e}. Exiting.")
            return

    npy_files_paths = glob.glob(os.path.join(input_folder_path, '*.npy'))
    if not npy_files_paths:
        print(f"No .npy files found in {input_folder_path}.")
        return

    for npy_file_path in npy_files_paths:
        try:
            base_name = os.path.basename(npy_file_path)
            file_name_no_ext, _ = os.path.splitext(base_name)
            print(f"\nProcessing file: {base_name}")
            rf_data_2d = np.load(npy_file_path)
            envelope_complex = hilbert(rf_data_2d, axis=0)
            envelope_abs = np.abs(envelope_complex)
            epsilon = 1e-9
            envelope_log_scaled = 20 * np.log10(envelope_abs + epsilon)
            fig, ax = plt.subplots()
            vmin = np.percentile(envelope_log_scaled, 5)
            vmax = np.percentile(envelope_log_scaled, 99)
            ax.imshow(envelope_log_scaled, cmap='gray', aspect='auto', vmin=vmin, vmax=vmax)
            ax.set_xticks([])
            ax.set_yticks([])
            output_file_name = f"{file_name_no_ext}.png"
            output_file_path = os.path.join(output_folder_path, output_file_name)
            fig.savefig(output_file_path, format='png', bbox_inches='tight', pad_inches=0)
            plt.close(fig)
        except FileNotFoundError:
            print(f"Error: File not found at {npy_file_path}. Skipping.")
        except Exception as e:
            print(f"An unexpected error occurred while processing {base_name}: {e}. Skipping.")
    print('\nB-mode image conversion complete!')

if __name__ == '__main__':
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    input_folder_path = filedialog.askdirectory(title='Select Folder Containing .npy RF Data Files')
    if not input_folder_path:
        print("No input folder selected. Exiting.")
        exit()
    print(f"Selected input folder: {input_folder_path}")
    output_folder_path = filedialog.askdirectory(title='Select Folder to Save .png B-mode Images')
    if not output_folder_path:
        print("No output folder selected. Exiting.")
        exit()
    print(f"Selected output folder: {output_folder_path}")

    generate_bmode_images_from_numpy(input_folder_path, output_folder_path)
