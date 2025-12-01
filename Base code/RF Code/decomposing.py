import numpy as np
import os
from PyEMD import EEMD
import tkinter as tk
from tkinter import filedialog

def decompose_rf_npy_to_imfs(rf_npy_path, n_imfs=8, axis=0):
    rf = np.load(rf_npy_path)
    print(f"Loaded RF data: {rf.shape}")
    out_dir = os.path.dirname(rf_npy_path)
    base = os.path.splitext(os.path.basename(rf_npy_path))[0]
    N1, N2 = rf.shape

    imfs_all = [np.zeros_like(rf, dtype=np.float32) for _ in range(n_imfs)]
    eemd = EEMD()
    # Decompose each scanline
    for idx in range(N2 if axis==0 else N1):
        signal = rf[:, idx] if axis == 0 else rf[idx, :]
        imfs = eemd.eemd(signal)
        # Pad or truncate to n_imfs
        if imfs.shape[0] < n_imfs:
            pad = np.zeros((n_imfs-imfs.shape[0], signal.size), dtype=imfs.dtype)
            imfs = np.vstack([imfs, pad])
        imfs = imfs[:n_imfs]
        for i in range(n_imfs):
            if axis == 0:
                imfs_all[i][:, idx] = imfs[i]
            else:
                imfs_all[i][idx, :] = imfs[i]
        if idx % 16 == 0:
            print(f"Processed {idx+1}/{N2 if axis==0 else N1} scanlines...", end="\r")

    imf_paths = []
    for i, imf in enumerate(imfs_all):
        out_path = os.path.join(out_dir, f"{base}_imf{i+1}.npy")
        np.save(out_path, imf)
        imf_paths.append(out_path)
        print(f"Saved IMF {i+1} to {out_path}")
    print("All IMFs saved!")
    return imf_paths

if __name__ == '__main__':
    # File selection prompt
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select 2D RF Data File (.npy)",
        filetypes=[("NumPy files", "*.npy")]
    )
    if not file_path:
        print("No file selected. Exiting.")
        exit()
    # Decompose and save
    decompose_rf_npy_to_imfs(file_path, n_imfs=8, axis=0)
