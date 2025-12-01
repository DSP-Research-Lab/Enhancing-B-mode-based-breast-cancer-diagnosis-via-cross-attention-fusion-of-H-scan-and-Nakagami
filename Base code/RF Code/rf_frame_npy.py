import os
import numpy as np

def extract_rf_frame_auto(rf_path, frame_index=25, header_len=38):
    # Load RF file as int16
    rf_data = np.fromfile(rf_path, dtype=np.int16)
    
    if rf_data.size < header_len:
        print("File too short to contain header.")
        return
    
    header = rf_data[:header_len]
    scanlines = int(header[4])
    depth = int(header[6])

    print(f"Detected from header: scanlines={scanlines}, depth={depth}")
    
    rf_signal = rf_data[header_len:]
    n_frames = rf_signal.size // (depth * scanlines)
    print(f"RF signal size: {rf_signal.size}, Estimated frames: {n_frames}")

    if frame_index >= n_frames:
        print(f"Requested frame {frame_index+1} out of range (only {n_frames} frames found).")
        return

    # Reshape to (frames, depth, scanlines)
    rf_3d = rf_signal[:n_frames * depth * scanlines].reshape((n_frames, depth, scanlines))

    # Extract requested frame (e.g., 26th: index 25)
    frame = rf_3d[frame_index, :, :]

    # Prepare .npy save path
    base = os.path.splitext(os.path.basename(rf_path))[0]
    out_dir = os.path.dirname(rf_path)
    out_path = os.path.join(out_dir, f"{base}_frame{frame_index+1}.npy")

    # Save frame as npy
    np.save(out_path, frame)
    print(f"Frame {frame_index+1} saved as {out_path}")

# Usage:
rf_file = r'N:\Normal-RF\New folder'  # <-- Change this to your actual file path
extract_rf_frame_auto(rf_file, frame_index=25, header_len=38)
