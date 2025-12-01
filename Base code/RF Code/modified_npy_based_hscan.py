import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import hilbert, convolve
from scipy.special import eval_hermite
from scipy.ndimage import convolve1d
import cv2
import os
import tkinter as tk
from tkinter import filedialog


from scipy.special import eval_hermite
import numpy as np
from math import sqrt, pi

def hermite_energy(order):
    prod = 1
    for k in range(1, order + 1):
        prod *= (2 * k - 1)
    return prod * sqrt(pi / 2)


# # ---- BUET-BUSD system parameters ----
# sampling_freq = 40.0  # MHz
# filter_len = 64   # samples (typical: 32~64)
# pulse_duration = 0.2  # microseconds (typical for 10 MHz)
# sigma = 0.05          # width of GH polynomial 
# # -------------------------------------

# def generate_gh_filter(order, length, sigma, fs_MHz, pulse_us):
#     t = np.linspace(-pulse_us/2, pulse_us/2, length)
#     gauss = np.exp(-t**2 / (2 * sigma**2))
#     herm = eval_hermite(order, t / sigma)
#     gh = gauss * herm
#     # --- Analytical energy normalization ---
#     E = hermite_energy(order)
#     gh = gh / np.sqrt(E)
#     return gh




def generate_matlab_style_gh_filter(order, Fs, length=256):
    a1 = np.linspace(-0.00000068125, 0.00000068125, length)
    x1 = a1 * Fs
    gh = eval_hermite(order, x1) * np.exp(-x1 ** 2)
    window = np.hamming(length)
    gh = gh * window
    E = hermite_energy(order)
    norm_const = 1 / sqrt(E)
    gh = norm_const * gh
    return gh



def plot_both_filter_freq(gh2, gh8, sampling_freq, title='GH Filter Frequency Response'):
    N = len(gh2)
    f = np.fft.fftfreq(N, d=1/sampling_freq)  # MHz
    gh2_fft = np.abs(np.fft.fft(gh2))
    gh8_fft = np.abs(np.fft.fft(gh8))
    plt.figure()
    plt.plot(f[:N//2], gh2_fft[:N//2], label='GH2', linewidth=2)
    plt.plot(f[:N//2], gh8_fft[:N//2], label='GH8', linewidth=2)
    plt.title(title)
    plt.xlabel("Frequency (MHz)")
    plt.ylabel("Amplitude")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def log_compression(env, db_range=50):
    eps = 1e-10
    env = env / (np.max(env) + eps)
    env_db = 20 * np.log10(env + eps)
    env_db = np.clip(env_db, -db_range, 0)
    return (env_db + db_range) / db_range

def hscan_with_envelopes(rf, order_low=2, order_high=8, filter_len=256, sigma=0.05,
                         log_compress=False, show_filters=False):
    rf = rf.astype(np.float32)
    gh2 = generate_matlab_style_gh_filter(2, 40e6, length=256)
    gh8 = generate_matlab_style_gh_filter(8, 40e6, length=256)  # For GH8, change normalization if you want!
    # gh2 = generate_gh_filter(order_low, filter_len, sigma, sampling_freq, pulse_duration)
    # gh8 = generate_gh_filter(order_high, filter_len, sigma, sampling_freq, pulse_duration)



    # if show_filters:
    #      plot_both_filter_freq(gh2, gh8, 40)


    # Energy normalization of filter outputs (divided by L2 norm)
    env2 = np.abs(hilbert(convolve1d(rf, gh2, axis=0, mode='reflect'), axis=0)) / (np.sqrt(np.sum(gh2**2)) + 1e-10)
    env8 = np.abs(hilbert(convolve1d(rf, gh8, axis=0, mode='reflect'), axis=0)) / (np.sqrt(np.sum(gh8**2)) + 1e-10)
    env_rf = np.abs(hilbert(rf, axis=0))

    print("env2 (pre-log): min =", env2.min(), "max =", env2.max(), "mean =", env2.mean())
    print("env8 (pre-log): min =", env8.min(), "max =", env8.max(), "mean =", env8.mean())
    print("env_rf (pre-log): min =", env_rf.min(), "max =", env_rf.max(), "mean =", env_rf.mean())

    if log_compress:
        env2 = log_compression(env2)
        env8 = log_compression(env8)
        env_rf = log_compression(env_rf)

    print("env2 (log): min =", env2.min(), "max =", env2.max(), "mean =", env2.mean())
    print("env8 (log): min =", env8.min(), "max =", env8.max(), "mean =", env8.mean())
    print("env_rf (log): min =", env_rf.min(), "max =", env_rf.max(), "mean =", env_rf.mean())

    # Normalize all channels to [0, 1] for display (extra precaution)
    env2 /= np.max(env2) + 1e-10
    env8 /= np.max(env8) + 1e-10
    env_rf /= np.max(env_rf) + 1e-10

    print("env2 (norm): min =", env2.min(), "max =", env2.max(), "mean =", env2.mean())
    print("env8 (norm): min =", env8.min(), "max =", env8.max(), "mean =", env8.mean())
    print("env_rf (norm): min =", env_rf.min(), "max =", env_rf.max(), "mean =", env_rf.mean())

    hscan_rgb = np.zeros_like(np.stack([env2, env_rf, env8], axis=-1))
    hscan_rgb[..., 0] = np.where(env2 > env8, env2, 0)
    hscan_rgb[..., 2] = np.where(env8 >= env2, env8, 0) 
    # G channel is env_rf; could be 0 if you want two-color H-scan

    return hscan_rgb

def dual_gamma_curve(img, dark_gamma=1.5, light_gamma=0.7):
    img = np.clip(img, 0, 1)
    return np.where(img < 0.5, 0.5 * np.power(2 * img, dark_gamma), 1 - 0.5 * np.power(2 * (1 - img), light_gamma))

# ---- Main script ----
root = tk.Tk()
root.withdraw()
file_path = filedialog.askopenfilename(
    title="Select RF Data File (.npy)",
    filetypes=[("NumPy files", "*.npy")]
)

if not file_path:
    print("No file selected. Exiting.")
    exit()

rf_data = np.load(file_path)
print("RF data shape:", rf_data.shape)

# Transpose if needed (BUET-BUSD: probably not needed, but check a scanline plot to confirm)
# rf_data = rf_data.T  # Uncomment only if orientation is wrong

# H-Scan with filter response visualization
hscan_image = hscan_with_envelopes(
    rf_data,
    log_compress=True,
    show_filters=True,   # set to False to skip frequency plots after first run
    filter_len=256,
    sigma=0.05
)
hscan_resized = cv2.resize(hscan_image, (512, 512), interpolation=cv2.INTER_LINEAR)

plt.figure(figsize=(12, 6))
plt.imshow(hscan_resized, aspect='auto')
plt.axis('off')
plt.title('H-Scan Image')
plt.tight_layout()
plt.show()

save_dir = os.path.dirname(file_path)
basename = os.path.splitext(os.path.basename(file_path))[0]
save_path = os.path.join(save_dir, f"{basename}_hscan.png")

# Convert to 8-bit and BGR for OpenCV
hscan_uint8 = np.clip(hscan_resized * 255, 0, 255).astype(np.uint8)
hscan_bgr = cv2.cvtColor(hscan_uint8, cv2.COLOR_RGB2BGR)

cv2.imwrite(save_path, hscan_bgr)
print(f"H-Scan image saved to: {save_path}")