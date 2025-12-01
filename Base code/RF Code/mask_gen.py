import os
from PIL import Image
import numpy as np

# Set your folders
image_folder = r'K:\------New-Data----\BUET_BUSD\Normal\Machine B-Mode'  
mask_folder = r'K:\------New-Data----\BUET_BUSD\Normal\Mask'   

os.makedirs(mask_folder, exist_ok=True)

for fname in os.listdir(image_folder):
    if fname.lower().endswith('.png'):
        img_path = os.path.join(image_folder, fname)
        img = Image.open(img_path)
        width, height = img.size
        # Create black mask (uint8, same shape, all zeros)
        mask = Image.fromarray(np.zeros((height, width), dtype=np.uint8))
        # Save with same filename in mask_folder
        mask.save(os.path.join(mask_folder, fname))
        print(f"Created mask for {fname}")

print("All masks generated successfully.")
