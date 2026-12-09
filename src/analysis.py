
import numpy as np
from PIL import Image


def calculate_pixel_area(mask):
    """
    Calculate wound area in pixels from a binary mask.
    White pixels represent the wound.
    """
    mask_array = np.asarray(mask)

    wound_pixels = np.sum(mask_array > 0)

    return int(wound_pixels)


def calculate_area_cm2(
    pixel_area,
    pixels_per_cm_x,
    pixels_per_cm_y=None
):
    """
    Convert pixel area to cm² using horizontal and vertical scales.

    If both scales are equal, the calibration is uniform.
    """

    if pixels_per_cm_y is None:
        pixels_per_cm_y = pixels_per_cm_x

    if pixels_per_cm_x <= 0 or pixels_per_cm_y <= 0:
        raise ValueError("Scale values must be positive.")

    area_cm2 = pixel_area / (
        pixels_per_cm_x * pixels_per_cm_y
    )

    return float(area_cm2)


def analyze_wound_area(
    mask,
    pixels_per_cm_x=None,
    pixels_per_cm_y=None
):
    """
    Calculate pixel area and, when calibration is available,
    physical wound area in cm².
    """

    pixel_area = calculate_pixel_area(mask)

    result = {
        "pixel_area": pixel_area,
        "area_cm2": None,
        "calibration_available": False
    }

    if pixels_per_cm_x is not None:
        if pixels_per_cm_y is None:
            pixels_per_cm_y = pixels_per_cm_x

        result["area_cm2"] = calculate_area_cm2(
            pixel_area,
            pixels_per_cm_x,
            pixels_per_cm_y
        )

        result["calibration_available"] = True

    return result
