
import cv2
import numpy as np


def analyze_color_distribution(image, mask):
    """
    Analyze color distribution inside the wound mask.

    image: RGB image as a NumPy array.
    mask: Binary mask where non-zero pixels represent the wound.
    """

    image = np.asarray(image)
    mask = np.asarray(mask)

    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Image must be an RGB image.")

    if mask.ndim != 2:
        raise ValueError("Mask must be a 2D array.")

    if image.shape[:2] != mask.shape:
        raise ValueError("Image and mask dimensions must match.")

    wound_pixels = mask > 0
    total_pixels = int(np.sum(wound_pixels))

    if total_pixels == 0:
        raise ValueError("The wound mask is empty.")

    # Convert RGB to HSV
    hsv = cv2.cvtColor(
        image.astype(np.uint8),
        cv2.COLOR_RGB2HSV
    )

    h = hsv[:, :, 0]
    s = hsv[:, :, 1]
    v = hsv[:, :, 2]

    # Color categories
    dark = (v < 50)

    yellow = (
        (h >= 15) &
        (h <= 35) &
        (s >= 50) &
        (v >= 50)
    )

    red_pink = (
        ((h <= 10) | (h >= 170)) &
        (s >= 40) &
        (v >= 50)
    )

    # Count only pixels inside the wound mask
    dark_count = int(np.sum(wound_pixels & dark))
    yellow_count = int(np.sum(wound_pixels & yellow))
    red_pink_count = int(np.sum(wound_pixels & red_pink))

    other_count = (
        total_pixels -
        dark_count -
        yellow_count -
        red_pink_count
    )

    categories = {
        "red_pink": red_pink_count,
        "yellow": yellow_count,
        "dark": dark_count,
        "other": other_count
    }

    distribution = {}

    for name, count in categories.items():
        distribution[name] = {
            "pixels": count,
            "percentage": round(
                (count / total_pixels) * 100,
                2
            )
        }

    return {
        "total_wound_pixels": total_pixels,
        "color_distribution": distribution
    }
