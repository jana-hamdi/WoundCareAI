
import numpy as np

def get_mask_dimensions(mask):
    mask_array = np.asarray(mask)
    rows, cols = np.where(mask_array > 0)

    if len(rows) == 0:
        raise ValueError("Wound mask is empty.")

    width_pixels = int(cols.max() - cols.min() + 1)
    height_pixels = int(rows.max() - rows.min() + 1)

    return width_pixels, height_pixels


def calibrate_with_doctor_measurements(
    mask,
    wound_length_cm,
    wound_width_cm
):
    if wound_length_cm <= 0 or wound_width_cm <= 0:
        raise ValueError("Measurements must be positive.")

    width_pixels, height_pixels = get_mask_dimensions(mask)

    # Assume the longest bounding-box dimension
    # corresponds to the doctor's wound length.
    if width_pixels >= height_pixels:
        length_pixels = width_pixels
        width_pixels_short = height_pixels
    else:
        length_pixels = height_pixels
        width_pixels_short = width_pixels

    pixels_per_cm_x = length_pixels / wound_length_cm
    pixels_per_cm_y = width_pixels_short / wound_width_cm

    pixel_area = int(np.sum(np.asarray(mask) > 0))

    area_cm2 = pixel_area / (
        pixels_per_cm_x * pixels_per_cm_y
    )

    return {
        "pixel_area": pixel_area,
        "pixels_per_cm_x": pixels_per_cm_x,
        "pixels_per_cm_y": pixels_per_cm_y,
        "area_cm2": float(area_cm2),
        "calibration_method": "doctor_measurement",
        "calibration_status": "approximate"
    }
