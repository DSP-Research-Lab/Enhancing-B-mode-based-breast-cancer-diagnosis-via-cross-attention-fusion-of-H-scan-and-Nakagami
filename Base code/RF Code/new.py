import os
from PIL import Image
from tkinter import Tk, filedialog

def get_base_filenames(folder, ext):
    """Return set of base filenames with the given extension in folder."""
    return set(
        os.path.splitext(f)[0]
        for f in os.listdir(folder)
        if f.lower().endswith(ext.lower()) and os.path.isfile(os.path.join(folder, f))
    )

def main():
    root = Tk()
    root.withdraw()

    print("Select IMAGE (.jpg) folder:")
    img_folder = filedialog.askdirectory(title="Select image (.jpg) folder")
    if not img_folder:
        print("No image folder selected.")
        return

    print("Select MASK (.png) folder:")
    mask_folder = filedialog.askdirectory(title="Select mask (.png) folder")
    if not mask_folder:
        print("No mask folder selected.")
        return

    img_bases = get_base_filenames(img_folder, '.jpg')
    mask_bases = get_base_filenames(mask_folder, '.png')

    print(f"\nImages: {len(img_bases)}, Masks: {len(mask_bases)}")

    # Check same amount and matching names
    missing_in_mask = img_bases - mask_bases
    missing_in_img = mask_bases - img_bases

    if missing_in_mask or missing_in_img:
        print("\n=== Filename mismatch found! ===")
        if missing_in_mask:
            print("Names in images but not in masks:")
            for name in sorted(missing_in_mask):
                print("  " + name)
        if missing_in_img:
            print("Names in masks but not in images:")
            for name in sorted(missing_in_img):
                print("  " + name)
        print("\nFix the mismatches before checking shape.")
        return

    print("All base filenames match. Checking dimensions...")

    # Check dimensions and resize mask if needed
    shape_mismatch = []
    for base in sorted(img_bases):
        img_path = os.path.join(img_folder, base + '.jpg')
        mask_path = os.path.join(mask_folder, base + '.png')
        try:
            with Image.open(img_path) as im:
                img_size = im.size  # (width, height)
            with Image.open(mask_path) as mk:
                mask_size = mk.size
                if img_size != mask_size:
                    shape_mismatch.append(base)
                    print(f"Size mismatch: {base} | Image: {img_size}, Mask: {mask_size} — resizing mask.")
                    # Resize the mask and overwrite it (use NEAREST to preserve labels)
                    resized_mask = mk.resize(img_size, resample=Image.NEAREST)
                    resized_mask.save(mask_path)
                # Optionally: else print(f"Match: {base}")
        except Exception as e:
            print(f"Error reading or resizing {base}: {e}")

    if not shape_mismatch:
        print("\nAll image/mask pairs have matching dimensions!")
    else:
        print(f"\n{len(shape_mismatch)} mask(s) resized to match their images.")

if __name__ == "__main__":
    main()
