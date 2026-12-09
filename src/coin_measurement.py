
import cv2
import numpy as np
from pathlib import Path


# Egyptian 1-pound coin assumed diameter.
# Verify the official physical diameter before using
# measurements as real-world clinical measurements.
COIN_DIAMETER_CM = 2.5

MIN_CONFIDENCE = 0.70
MIN_AXIS_RATIO = 0.80


def measure_coin(
    image_path,
    prediction,
    output_path="outputs/coin_measurement.jpg"
):
    """
    Estimate image scale using a detected Egyptian
    1-pound coin.

    Parameters:
        image_path: Original image path.
        prediction: One Roboflow prediction dictionary.
        output_path: Path to save the annotated image.

    Returns:
        Dictionary containing coin measurements
        and estimated pixels-per-centimeter scale.
    """

    # --------------------------------
    # 1. Load original image
    # --------------------------------

    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(
            f"Cannot read image: {image_path}"
        )

    image_h, image_w = image.shape[:2]

    # --------------------------------
    # 2. Read Roboflow prediction
    # --------------------------------

    x = float(prediction["x"])
    y = float(prediction["y"])
    width = float(prediction["width"])
    height = float(prediction["height"])

    confidence = float(prediction["confidence"])
    coin_class = prediction["class"]

    if coin_class != "1 pound":
        raise ValueError(
            f"Expected 1 pound, got {coin_class}"
        )

    if confidence < MIN_CONFIDENCE:
        raise ValueError(
            f"Coin confidence too low: {confidence:.3f}"
        )

    if width <= 0 or height <= 0:
        raise ValueError("Invalid coin bounding box.")

    # --------------------------------
    # 3. Convert bounding box to corners
    # --------------------------------

    x1 = int(x - width / 2)
    y1 = int(y - height / 2)

    x2 = int(x + width / 2)
    y2 = int(y + height / 2)

    # --------------------------------
    # 4. Expand bounding box for cropping
    # --------------------------------

    pad_x = int(width * 0.25)
    pad_y = int(height * 0.25)

    crop_x1 = max(0, x1 - pad_x)
    crop_y1 = max(0, y1 - pad_y)

    crop_x2 = min(image_w, x2 + pad_x)
    crop_y2 = min(image_h, y2 + pad_y)

    crop = image[
        crop_y1:crop_y2,
        crop_x1:crop_x2
    ]

    if crop.size == 0:
        raise ValueError("Invalid coin crop.")

    # --------------------------------
    # 5. Preprocessing
    # --------------------------------

    gray = cv2.cvtColor(
        crop,
        cv2.COLOR_BGR2GRAY
    )

    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        1.2
    )

    # --------------------------------
    # 6. Edge detection
    # --------------------------------

    edges = cv2.Canny(
        blurred,
        threshold1=40,
        threshold2=100
    )

    # --------------------------------
    # 7. Find contours
    # --------------------------------

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_NONE
    )

    expected_x = x - crop_x1
    expected_y = y - crop_y1

    min_dimension = min(width, height)

    candidates = []

    # --------------------------------
    # 8. Fit ellipses to candidate contours
    # --------------------------------

    for contour in contours:

        if len(contour) < 20:
            continue

        contour_area = cv2.contourArea(contour)

        if contour_area <= 0:
            continue

        ellipse = cv2.fitEllipse(contour)

        (cx, cy), (axis1, axis2), angle = ellipse

        major_axis = max(axis1, axis2)
        minor_axis = min(axis1, axis2)

        if major_axis <= 0 or minor_axis <= 0:
            continue

        # Reject very small or oversized ellipses
        if major_axis < min_dimension * 0.75:
            continue

        if major_axis > max(width, height) * 1.20:
            continue

        if minor_axis < min_dimension * 0.70:
            continue

        # Check ellipse center against Roboflow center
        center_distance = np.sqrt(
            (cx - expected_x) ** 2 +
            (cy - expected_y) ** 2
        )

        if center_distance > min_dimension * 0.25:
            continue

              # Calculate ratio for debugging only.
        # Canny contours may produce very low values,
        # so this is NOT used to reject candidates.
        ellipse_area = (
            np.pi * major_axis * minor_axis / 4
        )

        if ellipse_area <= 0:
            continue

        fill_ratio = contour_area / ellipse_area

        candidates.append({
            "ellipse": ellipse,
            "major_axis": major_axis,
            "minor_axis": minor_axis,
            "center_distance": center_distance,
            "fill_ratio": fill_ratio
        })

    if not candidates:
        raise ValueError(
            "Could not find a reliable outer coin contour."
        )

    # --------------------------------
    # 9. Select best ellipse candidate
    # --------------------------------

    best = max(
        candidates,
        key=lambda item: (
            item["major_axis"] * item["minor_axis"]
        )
    )

    ellipse = best["ellipse"]

    (cx, cy), (axis1, axis2), angle = ellipse

    major_axis = max(axis1, axis2)
    minor_axis = min(axis1, axis2)

    # --------------------------------
    # 10. Check perspective distortion
    # --------------------------------

    axis_ratio = minor_axis / major_axis

    if axis_ratio < MIN_AXIS_RATIO:
        raise ValueError(
            "Coin perspective distortion is too high. "
            "Please take a more top-down photo."
        )

    # --------------------------------
    # 11. Calculate image scale
    # --------------------------------

    pixels_per_cm_major = (
        major_axis / COIN_DIAMETER_CM
    )

    pixels_per_cm_minor = (
        minor_axis / COIN_DIAMETER_CM
    )

    # Representative scale using both axes
    pixels_per_cm = np.sqrt(
        pixels_per_cm_major * pixels_per_cm_minor
    )

    # --------------------------------
    # 12. Convert center to original coordinates
    # --------------------------------

    original_center = (
        int(cx + crop_x1),
        int(cy + crop_y1)
    )

    # --------------------------------
    # 13. Draw detection and ellipse
    # --------------------------------

    result = image.copy()

    # Roboflow bounding box
    cv2.rectangle(
        result,
        (max(0, x1), max(0, y1)),
        (min(image_w - 1, x2), min(image_h - 1, y2)),
        (255, 0, 0),
        2
    )

    # Fitted ellipse
    adjusted_ellipse = (
        original_center,
        (float(axis1), float(axis2)),
        float(angle)
    )

    cv2.ellipse(
        result,
        adjusted_ellipse,
        (0, 255, 0),
        3
    )

    cv2.circle(
        result,
        original_center,
        4,
        (0, 0, 255),
        -1
    )

    # --------------------------------
    # 14. Save annotated image
    # --------------------------------

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cv2.imwrite(
        str(output_path),
        result
    )

    # --------------------------------
    # 15. Return measurements
    # --------------------------------

    return {
        "coin_class": coin_class,
        "confidence": round(confidence, 4),

        "major_axis_pixels": round(
            float(major_axis), 2
        ),

        "minor_axis_pixels": round(
            float(minor_axis), 2
        ),

        "pixels_per_cm_major": round(
            float(pixels_per_cm_major), 2
        ),

        "pixels_per_cm_minor": round(
            float(pixels_per_cm_minor), 2
        ),

        "pixels_per_cm": round(
            float(pixels_per_cm), 2
        ),

        "axis_ratio": round(
            float(axis_ratio), 3
        ),

        "ellipse_center": original_center,

        "ellipse_fill_ratio": round(
            float(best["fill_ratio"]), 3
        ),

        "output_path": str(output_path),

        "calibration_method": "coin",

        "calibration_status": "approximate"
    }
