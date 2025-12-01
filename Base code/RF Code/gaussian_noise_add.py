import os
import numpy as np
import cv2

# Folders
input_folder = r'N:\----Denoising-----\Clean'   # Change to your folder
output_folder = r'N:\----Denoising-----\Noisy_Gaussian'  # Change to your folder
os.makedirs(output_folder, exist_ok=True)

for fname in os.listdir(input_folder):
    if fname.lower().endswith('.bmp'):
        # Load and normalize image to [0, 1]
        img = cv2.imread(os.path.join(input_folder, fname), cv2.IMREAD_GRAYSCALE)
        img = img.astype(np.float32) / 255.0

        # Sample noise variance for this image
        sigma2 = np.random.uniform(0.25, 0.75)
        sigma = np.sqrt(sigma2)

        # Generate additive Gaussian noise
        noise = np.random.normal(0, sigma, size=img.shape)

        # Add noise
        noisy = img + noise

        # Clip to [0, 1] and convert back to uint8
        noisy = np.clip(noisy, 0, 1)
        noisy_uint8 = (noisy * 255).round().astype(np.uint8)

        # Save to output folder with the original filename
        cv2.imwrite(os.path.join(output_folder, fname), noisy_uint8)

print('Additive Gaussian noisy images saved to:', output_folder)
