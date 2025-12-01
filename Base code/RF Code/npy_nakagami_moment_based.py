import numpy as np
import os
import glob
from scipy.signal import hilbert
from scipy.stats import gamma
from PIL import Image
from tqdm import tqdm

def compute_nakagami_m(image, block_size=(24, 24), step=(1, 1)):
    win_h, win_w = block_size
    step_y, step_x = step
    rows, cols = image.shape
    padded = np.pad(image, ((win_h//2, win_h//2), (win_w//2, win_w//2)), mode='reflect')
    shapeImg = np.zeros(((rows - 1)//step_y + 1, (cols - 1)//step_x + 1))
    threshold = np.percentile(image, 95)
    for yi, y in enumerate(range(0, rows, step_y)):
        for xi, x in enumerate(range(0, cols, step_x)):
            sy = y
            sx = x
            sample = padded[sy:sy+win_h, sx:sx+win_w]
            sample = sample[sample <= threshold]
            if sample.size < 10:
                shapeImg[yi, xi] = np.nan
                continue
            sample_norm = sample - np.min(sample)
            max_val = np.max(sample_norm)
            if max_val == 0:
                shapeImg[yi, xi] = np.nan
                continue
            sample_norm = (sample_norm / max_val) * 999 + 1
            phat = gamma.fit(sample_norm**2, floc=0)
            shapeImg[yi, xi] = phat[0]
    return shapeImg

def process_folder(folder):
    import matplotlib.cm as cm
    import cv2
    npy_files = glob.glob(os.path.join(folder, '*.npy'))
    print(f"Found {len(npy_files)} .npy files.")
    for file_path in tqdm(npy_files):
        basename = os.path.splitext(os.path.basename(file_path))[0]
        try:
            rf_data = np.load(file_path)
            rf_data = rf_data - np.mean(rf_data, axis=0)
            envelope = np.abs(hilbert(rf_data, axis=0))
            shape_img = compute_nakagami_m(envelope, block_size=(24, 24), step=(1, 1))
            vmin = np.nanmin(shape_img)
            vmax = np.nanmax(shape_img)
            shape_img_norm = (shape_img - vmin) / (vmax - vmin + 1e-10)
            colormap = (cm.get_cmap('jet')(shape_img_norm)[:, :, :3] * 255).astype(np.uint8)
            # --- Resize to 512x512 ---
            colormap_resized = cv2.resize(colormap, (512, 512), interpolation=cv2.INTER_LINEAR)
            img = Image.fromarray(colormap_resized)
            png_path = os.path.join(folder, f"{basename}.png")
            img.save(png_path)
        except Exception as e:
            print(f"Error processing {basename}: {e}")

if __name__ == "__main__":
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    folder_path = filedialog.askdirectory(title='Select folder containing .npy files')
    if folder_path:
        process_folder(folder_path)
    else:
        print('No folder selected.')
