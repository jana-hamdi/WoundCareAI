
import numpy as np

from src.analysis import calculate_pixel_area, calculate_area_cm2


def get_mask_dimensions(mask):
    """Return wound bounding-box width and height in pixels."""
    mask_array = np.asarray(mask)
    rows, cols = np.where(mask_array > 0)

    if len(rows) == 0:
        raise ValueError("Wound mask is empty.")

    width_pixels = int(cols.max() - cols.min() + 1)
    height_pixels = int(rows.max() - rows.min() + 1)

    return width_pixels, height_pixels


def create_clinic_calibration(
    mask,
    wound_length_cm,
    wound_width_cm,
    camera_setup_id=None
):
    """
    Create a reusable clinic calibration profile.

    Doctor measurements are entered during the first clinic visit.
    The returned profile can be saved by the backend/database
    and reused for subsequent visits using the same camera setup.
    """

    if wound_length_cm <= 0 or wound_width_cm <= 0:
        raise ValueError("Measurements must be positive.")

    width_pixels, height_pixels = get_mask_dimensions(mask)

    # Match the doctor's length to the longer wound dimension.
    if width_pixels >= height_pixels:
        pixels_per_cm_x = width_pixels / wound_length_cm
        pixels_per_cm_y = height_pixels / wound_width_cm
    else:
        pixels_per_cm_x = width_pixels / wound_width_cm
        pixels_per_cm_y = height_pixels / wound_length_cm

    if pixels_per_cm_x <= 0 or pixels_per_cm_y <= 0:
        raise ValueError("Calibration scales must be positive.")

    profile = {
        "pixels_per_cm_x": float(pixels_per_cm_x),
        "pixels_per_cm_y": float(pixels_per_cm_y),
        "calibration_method": "doctor_measurement",
        "calibration_status": "approximate",
        "camera_setup_id": camera_setup_id,
        "reference_length_cm": float(wound_length_cm),
        "reference_width_cm": float(wound_width_cm)
    }

    return profile


def calculate_area_with_saved_calibration(mask, profile):
    """
    Calculate wound area using an existing clinic calibration profile.
    No new doctor measurements are required.
    """

    if not isinstance(profile, dict):
        raise ValueError("A valid calibration profile is required.")

    pixels_per_cm_x = profile.get("pixels_per_cm_x")
    pixels_per_cm_y = profile.get("pixels_per_cm_y")

    if pixels_per_cm_x is None or pixels_per_cm_y is None:
        raise ValueError("Calibration profile is missing scale values.")

    if pixels_per_cm_x <= 0 or pixels_per_cm_y <= 0:
        raise ValueError("Calibration scales must be positive.")

    pixel_area = calculate_pixel_area(mask)

    area_cm2 = calculate_area_cm2(
        pixel_area,
        pixels_per_cm_x,
        pixels_per_cm_y
    )

    return {
        "pixel_area": pixel_area,
        "area_cm2": area_cm2,
        "pixels_per_cm_x": float(pixels_per_cm_x),
        "pixels_per_cm_y": float(pixels_per_cm_y),
        "calibration_method": "doctor_measurement",
        "calibration_status": profile.get(
            "calibration_status", "approximate"
        )
    }


def calibrate_with_doctor_measurements(
    mask,
    wound_length_cm,
    wound_width_cm
):
    """
    Backward-compatible function for the existing calibration tests.
    Creates a temporary profile and calculates the current visit area.
    """

    profile = create_clinic_calibration(
        mask,
        wound_length_cm,
        wound_width_cm
    )

    return calculate_area_with_saved_calibration(mask, profile)
