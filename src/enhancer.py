import cv2
import numpy as np

def apply_sharpen(image, strength=1.0):
    """
    Apply sharpening to the image using the Unsharp Masking (USM) technique.
    
    Args:
        image: Input image (numpy array).
        strength: Factor determining how aggressive the sharpening is (0.0 to 2.0+).
                  Higher values increase edge contrast but may introduce halo artifacts.
    
    Returns:
        Sharpened image.
    """
    # Algorithm: Sharpened = Original + (Original - Blurred) * Strength
    # We blur the image to get the low-frequency components (smooth areas).
    # Then we subtract this from the original to get high-frequency components (edges).
    # Finally, we add these weighted edges back to the original image to pop them out.
    gaussian = cv2.GaussianBlur(image, (0, 0), 2.0)
    unsharp_image = cv2.addWeighted(image, 1.0 + strength, gaussian, -strength, 0)
    return unsharp_image

def apply_hdr(image):
    """
    Apply a 'HDR-like' effect using CLAHE (Contrast Limited Adaptive Histogram Equalization).
    
    Standard Histogram Equalization works globally, which can wash out images.
    CLAHE works locally (in tiles), enhancing local contrast without blowing out noise.
    
    We convert to LAB color space to operate strictly on Luminance (L-channel),
    ensuring that we only change brightness/contrast and NOT color hue/saturation.
    
    Returns:
        Image with enhanced local contrast.
    """
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    # ClipLimit limits the contrast amplification to avoid amplifying noise in flat areas.
    # TileGridSize determines the size of the local area to examine.
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    cl = clahe.apply(l)
    
    merged = cv2.merge((cl, a, b))
    result = cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)
    return result
