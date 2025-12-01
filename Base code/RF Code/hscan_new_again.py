import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import hilbert
from scipy.ndimage import convolve1d
from scipy.special import eval_hermite
import tkinter as tk
from tkinter import filedialog

def generate_gh_filter(order, length=16, sigma=0.6):
    x = np.linspace(-3, 3, length)
    gauss = np.exp(-x**2 / (2 * sigma**2))
    herm = eval_hermite(order, x)
    gh = gauss * herm
    gh /= np.sqrt(np.sum(gh ** 2))
    return gh

def log_compress(env, db_range=50):
    eps = 1e-10
    env_db = 20 * np.log10(env + eps)
    env_db = np.clip(env_db, -db_range, 0)
    return (env_db + db_range) / db_range

root = tk.Tk(); root.withdraw()
file_path = filedialog.askopenfilename(title="Select RF Data File (.npy)", filetypes=[("NumPy files", "*.npy")])
if not file_path:
    print("No file selected. Exiting."); exit()
rf = np.load(file_path)
print("RF shape:", rf.shape)

# Confirm which axis is A-line
plt.plot(rf[:,0]); plt.title('First column - Should be oscillatory A-line'); plt.show()

axis = 0  # Because columns are A-lines in your case

gh2 = generate_gh_filter(2, 64, 0.6)
gh8 = generate_gh_filter(8, 64, 0.6)

env2 = np.abs(hilbert(convolve1d(rf, gh2, axis=axis, mode='reflect'), axis=axis))
env8 = np.abs(hilbert(convolve1d(rf, gh8, axis=axis, mode='reflect'), axis=axis))

env2 = log_compress(env2, db_range=50)
env8 = log_compress(env8, db_range=50)

# Normalize each envelope to its own max
env2 /= (np.max(env2) + 1e-10)
env8 /= (np.max(env8) + 1e-10)

hscan_rgb = np.zeros(rf.shape + (3,), dtype=np.float32)
hscan_rgb[..., 0] = env2  # Red
hscan_rgb[..., 2] = env8  # Blue

plt.figure(figsize=(10, 5))
plt.imshow(hscan_rgb, aspect='auto')
plt.axis('off')
plt.title('H-scan RGB Image')
plt.show()
