import cv2
import numpy as np

def apply_sharpen(image, strength=1.0):
    """
    Apply sharpening to the image using a kernel.
    Strength determines how aggressive the sharpening is (0.0 to 2.0+).
    """
    # implementation of Unsharp Masking (USM) technique.
    # Formula: Sharpened = Original + (Original - Blurred) * Strength
    # This enhances edges by amplifying the difference between the original and the blurred version.
    gaussian = cv2.GaussianBlur(image, (0, 0), 2.0)
    unsharp_image = cv2.addWeighted(image, 1.0 + strength, gaussian, -strength, 0)
    return unsharp_image

def apply_hdr(image):
    """
    Apply 'HDR-like' effect using CLAHE (Contrast Limited Adaptive Histogram Equalization).
    Converts to LAB color space to operate only on Luminance (L-channel).
    """
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    # Apply CLAHE to the L-channel (Luminance).
    # This improves local contrast in dark/bright areas while preserving color fidelity in A/B channels.
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    cl = clahe.apply(l)
    
    merged = cv2.merge((cl, a, b))
    result = cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)
    return result
