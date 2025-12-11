
import cv2
import numpy as np
import os
from .localization import loc

def process_images(folder_path, output_path, zoom_in=True, static_mode=False, log_callback=print):
    """
    Processes images in the specified folder to remove noise/particles using Temporal Median Denoising.
    
    This technique relies on aligning all frames to a single reference frame (homography)
    and then calculating the median pixel value across the stack. This effectively removes
    transient artifacts (snow, localized noise, moving particles) that are not present in the majority
    of frames at that specific coordinate.

    Args:
        folder_path (str): Path to the folder containing image frames.
        output_path (str): Path where the final processed image will be saved.
        zoom_in (bool): If True, assumes the camera is zooming IN (uses last frame as reference).
                        If False, assumes zooming OUT (uses first frame as reference).
                        This is crucial for resolution preservation.
        static_mode (bool): If True, skips alignment (assumes camera is stationary).
        log_callback (func): Function to send log messages to the UI.
    """
    
    files = sorted([f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.png', '.jpeg'))])
    if not files:
        log_callback(loc.get("invalid_folder") + f" {folder_path}")
        return

    aligned_images = []
    total_files = len(files)

    if static_mode:
        log_callback("STATIC MODE: Skipping alignment. Assuming perfect camera stability.")
        
        for i, file_name in enumerate(files):
            # Skip if it happens to be the output file itself
            if file_name == os.path.basename(output_path):
                continue
            
            img_path = os.path.join(folder_path, file_name)
            img = cv2.imread(img_path)
            if img is None:
                continue
            
            aligned_images.append(img)
            
    else:
        # Select Reference Frame
        # The reference frame should be the one with the highest detail/resolution for the target area.
        # For Zoom IN, the last frame is usually the most detailed view of the subject.
        if zoom_in:
            log_callback("ZOOM IN Mode: Using the LAST image as reference.")
            base_file = files[-1]
        else:
            log_callback("ZOOM OUT Mode: Using the FIRST image as reference.")
            base_file = files[0]

        base_img = cv2.imread(os.path.join(folder_path, base_file))
        if base_img is None:
            log_callback(f"Error: Could not read base image: {base_file}")
            return

        h, w = base_img.shape[:2]
        
        # Initialize SIFT detector (Scale-Invariant Feature Transform)
        # SIFT is robust to scale and rotation changes, essential for zoom sequences.
        sift = cv2.SIFT_create()
        kp1, des1 = sift.detectAndCompute(base_img, None)

        for i, file_name in enumerate(files):
            # Skip if it happens to be the output file itself
            if file_name == os.path.basename(output_path):
                continue
            
            img_path = os.path.join(folder_path, file_name)
            img = cv2.imread(img_path)
            if img is None:
                continue

            log_callback(loc.get("log_aligning", i+1, total_files, file_name))
            
            # Detect features in current frame
            kp2, des2 = sift.detectAndCompute(img, None)
            
            if des1 is None or des2 is None or len(kp2) < 2:
                continue

            # Feature Matching using FLANN (Fast Library for Approximate Nearest Neighbors)
            FLANN_INDEX_KDTREE = 1
            index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
            search_params = dict(checks=50)
            
            flann = cv2.FlannBasedMatcher(index_params, search_params)
            matches = flann.knnMatch(des1, des2, k=2)

            # Apply Lowe's Ratio Test to filter good matches
            # Discard matches where the nearest neighbor is not significantly closer than the second nearest.
            good_matches = []
            for m, n in matches:
                if m.distance < 0.7 * n.distance:
                    good_matches.append(m)

            if len(good_matches) < 4:
                log_callback(loc.get("log_skip_matches", file_name))
                continue

            # Extract location of good matches
            src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
            dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

            # Find Homography Matrix (Perspective Transformation)
            # RANSAC is used to handle outliers in the matches.
            M, mask = cv2.findHomography(dst_pts, src_pts, cv2.RANSAC, 5.0)
            
            if M is None:
                log_callback(loc.get("log_skip_homography", file_name))
                continue

            # Warp the current image to align with the base image
            warped_img = cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LANCZOS4)
            aligned_images.append(warped_img)

    if not aligned_images:
        log_callback("Critical Error: No images could be aligned.")
        return

    # Calculate Temporal Median
    # This is the core noise reduction step.
    log_callback(loc.get("log_calculating_median"))
    stack = np.array(aligned_images, dtype=np.float32)
    median_frame = np.median(stack, axis=0).astype(np.uint8)
    
    cv2.imwrite(output_path, median_frame)
    log_callback(loc.get("success") + f"\n{output_path}")
