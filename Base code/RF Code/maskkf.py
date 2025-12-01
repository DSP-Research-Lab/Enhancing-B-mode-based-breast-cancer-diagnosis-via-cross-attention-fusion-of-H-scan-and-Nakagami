import os
import shutil

# === MODIFY THESE PATHS ===
source1_root = r'K:\doc\Multi-center-validation\BMC\Mask\New folder\Bmode'       # Folder with FoldXX/test/benign|malignant/images
source2_root = r'K:\doc\Multi-center-validation\BMC\Mask\New folder\maskss'       # Folder with all images (flat, no subfolders)
target_root  = r'K:\doc\Multi-center-validation\BMC\Mask\New folder\src_mask'   # Folder with FoldXX/Benign|Malignant/

folds = ['Fold11', 'Fold22', 'Fold33', 'Fold44', 'Fold55']
categories_src = ['benign', 'malignant']
categories_tgt = {'benign': 'Benign', 'malignant': 'Malignant'}

for fold in folds:
    test_path = os.path.join(source1_root, fold, 'test')
    for cat in categories_src:
        src_cat_dir = os.path.join(test_path, cat)
        tgt_cat_dir = os.path.join(target_root, fold, categories_tgt[cat])
        if not os.path.isdir(src_cat_dir):
            print('Missing source folder:', src_cat_dir)
            continue
        if not os.path.isdir(tgt_cat_dir):
            print('Missing target folder:', tgt_cat_dir)
            continue

        for fname in os.listdir(src_cat_dir):
            src2_file = os.path.join(source2_root, fname)
            tgt_file = os.path.join(tgt_cat_dir, fname)
            if os.path.isfile(src2_file):
                shutil.copy2(src2_file, tgt_file)
                print(f"Copied: {src2_file} --> {tgt_file}")
            else:
                print(f"File {fname} not found in Source2, skipped.")

print('Matching and copying complete.')
