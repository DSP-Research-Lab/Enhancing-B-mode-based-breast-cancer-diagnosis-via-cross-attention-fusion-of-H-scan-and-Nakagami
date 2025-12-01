import numpy as np
import scipy.io
import glob
import os

def convert_npy_to_mat(folder):
    npy_files = glob.glob(os.path.join(folder, '*.npy'))
    for npy_file in npy_files:
        data = np.load(npy_file)
        mat_filename = os.path.splitext(npy_file)[0] + '.mat'
        # Save with variable name 'data' (like MATLAB convention)
        scipy.io.savemat(mat_filename, {'data': data})
        print(f"Converted: {npy_file} --> {mat_filename}")

# === Example usage ===
convert_npy_to_mat(r'N:\Normal-RF\RF\image_Rf')
