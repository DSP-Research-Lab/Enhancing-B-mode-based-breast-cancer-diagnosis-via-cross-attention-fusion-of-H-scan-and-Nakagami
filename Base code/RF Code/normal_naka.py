import numpy as np
import os
import glob
from scipy.signal import hilbert
from scipy.stats import gamma
import matplotlib.pyplot as plt

def nakagami_m(sample):
    threshold = np.percentile(sample, 95)
    sample = sample[sample <= threshold]
    if len(sample) == 0:
        return np.nan
    sample = sample - np.min(sample)
    max_val = np.max(sample)
    if max_val == 0:
        sample = np.ones_like(sample)
    else:
        sample = (sample / max_val) * 999 + 1
    if np.any(sample > 0):
        try:
            shape, loc, scale = gamma.fit(sample ** 2, floc=0)
            return shape
        except:
            return np.nan
    else:
        return np.nan

def process_file(filepath, block_size=(24,24), step=1, output_folder=None, use_hilbert=True):
    data = np.load(filepath)
    if use_hilbert:
        data = np.abs(hilbert(data, axis=0))
    padded = np.pad(data, ((block_size[0]//2,),(block_size[1]//2,)), mode='edge')
    rows, cols = padded.shape
    resY = range(0, rows - block_size[0] + 1, step)
    resX = range(0, cols - block_size[1] + 1, step)
    shape_img = np.zeros((len(resY), len(resX)))
    for i, y in enumerate(resY):
        for j, x in enumerate(resX):
            block = padded[y:y + block_size[0], x:x + block_size[1]]
            m = nakagami_m(block.flatten())
            shape_img[i, j] = m if m is not None else np.nan

    plt.figure(figsize=(6, 6))
    plt.imshow(shape_img, cmap='jet', aspect='auto')
    plt.axis('off')
    plt.tight_layout(pad=0)
    base = os.path.splitext(os.path.basename(filepath))[0]
    if output_folder is not None:
        os.makedirs(output_folder, exist_ok=True)
        outpath = os.path.join(output_folder, base + '.png')
    else:
        outpath = base + '.png'
    plt.savefig(outpath, bbox_inches='tight', pad_inches=0, dpi=150)
    plt.close()
    print(f'Saved {outpath}')

def process_folder(input_folder, output_folder, use_hilbert=True):
    npy_files = glob.glob(os.path.join(input_folder, '*.npy'))
    for filepath in npy_files:
        process_file(filepath, output_folder=output_folder, use_hilbert=use_hilbert)

# === Example Usage ===
process_folder(r'N:\Normal-RF\Videos\BMODE\NAKAGAMI', r'N:\Normal-RF\Videos\BMODE\NAKAGAMI\New folder', use_hilbert=True)

