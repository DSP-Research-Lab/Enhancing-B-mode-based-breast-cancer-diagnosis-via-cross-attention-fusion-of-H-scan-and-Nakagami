import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import hilbert, convolve
import tkinter as tk
from tkinter import filedialog
from scipy.special import eval_hermite

def gauss_hermite(order, t, sigma=0.6):
    # Energy-normalized Hermite-Gaussian
    Hn = eval_hermite(order, t / sigma)
    G = np.exp(-0.5 * (t / sigma)**2)
    filt = G * Hn
    filt /= np.sqrt(np.sum(filt**2))  # Normalize energy
    return filt

def log_compress(env, db_range=50):
    env = np.maximum(env, 1e-10)
    env_db = 20 * np.log10(env)
    env_db = np.clip(env_db, -db_range, 0)
    env_norm = (env_db + db_range) / db_range
    return env_norm

def filter_envelope(rf_data, filt):
    filtered = np.apply_along_axis(lambda x: convolve(x, filt, mode='same'), axis=0, arr=rf_data)
    envelope = np.abs(hilbert(filtered, axis=0))
    return envelope

def select_file_and_hscan():
    # File selection dialog (no main window)
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select .npy RF file",
        filetypes=[("NumPy files", "*.npy")]
    )
    if not file_path:
        print("No file selected. Exiting.")
        return

    print(f"Selected file: {file_path}")
    rf_data = np.load(file_path)
    print("RF shape:", rf_data.shape)

    # Plot A-line to confirm correct orientation
    plt.plot(rf_data[:,0])
    plt.title("First column (should be oscillatory A-line)")
    plt.show()

    # Parameters
    filter_len = 64
    sigma = 0.6
    t = np.linspace(-3, 3, filter_len)
    gh2 = gauss_hermite(2, t, sigma)
    gh8 = gauss_hermite(8, t, sigma)

    # Filtering and envelope detection
    env2 = filter_envelope(rf_data, gh2)
    env8 = filter_envelope(rf_data, gh8)
    env_rf = np.abs(hilbert(rf_data, axis=0))

    # Log compression
    env2 = log_compress(env2)
    env8 = log_compress(env8)
    env_rf = log_compress(env_rf)

    # Normalize each envelope globally
    env2 /= (np.max(env2) + 1e-10)
    env8 /= (np.max(env8) + 1e-10)
    env_rf /= (np.max(env_rf) + 1e-10)

    # Create RGB H-scan image (as in the literature)
    hscan_rgb = np.stack([env2, env_rf, env8], axis=-1)

    # Also create dominant hue (winner-take-all R/B)
    dom_hue = np.zeros_like(hscan_rgb)
    mask_rb = env2 > env8
    dom_hue[..., 0] = mask_rb * env2
    dom_hue[..., 2] = ~mask_rb * env8
    # G left as zero

    # Show both images
    plt.figure(figsize=(8, 6))
    plt.imshow(hscan_rgb, aspect='auto')
    plt.title("H-scan RGB Image (R=GH2, G=env, B=GH8)")
    plt.xlabel("Scan Line")
    plt.ylabel("Depth (Sample)")
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(8, 6))
    plt.imshow(dom_hue, aspect='auto')
    plt.title("H-scan Dominant Hue (Red=Large, Blue=Small scatterers)")
    plt.xlabel("Scan Line")
    plt.ylabel("Depth (Sample)")
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    select_file_and_hscan()
