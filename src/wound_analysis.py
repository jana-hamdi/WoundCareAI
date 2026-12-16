
import os
from pathlib import Path

import uuid
import shutil

import numpy as np
from PIL import Image
from dotenv import load_dotenv
from inference_sdk import InferenceHTTPClient, InferenceConfiguration

from src.predict import predict
from src.coin_measurement import measure_coin
from src.analysis import analyze_wound_area
from src.color_analysis import analyze_color_distribution
from src.doctor_calibration import (
    create_clinic_calibration,
    calculate_area_with_saved_calibration
)


MODEL_ID = "coin-vwpuw/2"
MIN_COIN_CONFIDENCE = 0.70
COIN_PADDING_RATIO = 0.12


def get_roboflow_client():
    load_dotenv()

    api_key = os.getenv("ROBOFLOW_API_KEY")

    if not api_key:
        raise ValueError("ROBOFLOW_API_KEY is missing from .env")

    return InferenceHTTPClient(
        api_url="https://serverless.roboflow.com",
        api_key=api_key
    ).configure(
        InferenceConfiguration(api_key_transport="header")
    )


def detect_coin(image_path):
    client = get_roboflow_client()

    result = client.infer(
        str(image_path),
        model_id=MODEL_ID
    )

    predictions = result.get("predictions", [])

    valid_coins = [
        p for p in predictions
        if p.get("class") == "1 pound"
        and float(p.get("confidence", 0)) >= MIN_COIN_CONFIDENCE
    ]

    if not valid_coins:
        raise ValueError(
            "No reliable 1-pound coin detected. "
            "Please check the image and coin visibility."
        )

    return max(
        valid_coins,
        key=lambda p: float(p["confidence"])
    )


def create_coin_exclusion_mask(image_size, prediction):
    image_width, image_height = image_size

    x = float(prediction["x"])
    y = float(prediction["y"])
    width = float(prediction["width"])
    height = float(prediction["height"])

    padding_x = width * COIN_PADDING_RATIO
    padding_y = height * COIN_PADDING_RATIO

    x1 = max(0, int(x - width / 2 - padding_x))
    y1 = max(0, int(y - height / 2 - padding_y))

    x2 = min(image_width, int(x + width / 2 + padding_x))
    y2 = min(image_height, int(y + height / 2 + padding_y))

    exclusion_mask = np.zeros(
        (image_height, image_width),
        dtype=bool
    )

    exclusion_mask[y1:y2, x1:x2] = True

    return exclusion_mask


def analyze_wound_image(
    image_path,
    calibration_method="coin",
    doctor_length_cm=None,
    doctor_width_cm=None,
    clinic_calibration_profile=None,
    camera_setup_id=None
):
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # 1. Read original image
    image = Image.open(image_path).convert("RGB")
    image_array = np.array(image)

    # 2. Run wound segmentation
    mask_image = predict(image_path)
    mask_array = np.array(mask_image)

    if mask_array.shape != image_array.shape[:2]:
        raise ValueError(
            "Image and predicted mask dimensions do not match."
        )

    mask_array = np.where(
        mask_array > 0, 255, 0
    ).astype(np.uint8)

    coin_result = None
    calibration_profile = None

    # 3. Calibration
    if calibration_method == "coin":

        coin_prediction = detect_coin(image_path)

        coin_result = measure_coin(
            image_path,
            coin_prediction
        )

        exclusion_mask = create_coin_exclusion_mask(
            image.size,
            coin_prediction
        )

        mask_array[exclusion_mask] = 0

        scale = coin_result["pixels_per_cm"]

        area_result = analyze_wound_area(
            mask_array,
            pixels_per_cm_x=scale,
            pixels_per_cm_y=scale
        )

        calibration_status = "approximate"

    elif calibration_method == "doctor":

        if clinic_calibration_profile is not None:

            # Follow-up visit: reuse saved clinic profile
            profile_camera_id = clinic_calibration_profile.get(
                "camera_setup_id"
            )

            if (
                camera_setup_id is not None
                and profile_camera_id is not None
                and camera_setup_id != profile_camera_id
            ):
                raise ValueError(
                    "Calibration profile does not match this camera setup."
                )

            calibration_profile = clinic_calibration_profile

            area_result = calculate_area_with_saved_calibration(
                mask_array,
                clinic_calibration_profile
            )

        else:

            # First clinic visit: create a new profile
            if (
                doctor_length_cm is None
                or doctor_width_cm is None
            ):
                raise ValueError(
                    "Doctor measurements are required "
                    "to create the first clinic calibration profile."
                )

            calibration_profile = create_clinic_calibration(
                mask_array,
                doctor_length_cm,
                doctor_width_cm,
                camera_setup_id=camera_setup_id
            )

            area_result = calculate_area_with_saved_calibration(
                mask_array,
                calibration_profile
            )

        calibration_status = area_result["calibration_status"]

    elif calibration_method == "none":

        area_result = analyze_wound_area(mask_array)
        calibration_status = "not_available"

    else:
        raise ValueError("Unknown calibration method.")

    # 4. Analyze colors using the cleaned wound mask
    color_result = analyze_color_distribution(
        image_array,
        mask_array
    )

    
    # 5. Save all visit files with unique filenames
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    visit_id = uuid.uuid4().hex

    original_image_path = output_dir / f"{visit_id}_original{image_path.suffix.lower()}"
    mask_path = output_dir / f"{visit_id}_wound_mask.png"
    overlay_path = output_dir / f"{visit_id}_wound_overlay.png"

    shutil.copy2(image_path, original_image_path)
    Image.fromarray(mask_array).save(mask_path)

    overlay = image_array.copy()
    wound_pixels = mask_array > 0

    red = np.array([255, 0, 0], dtype=np.uint8)

    overlay[wound_pixels] = (
        0.6 * overlay[wound_pixels] +
        0.4 * red
    ).astype(np.uint8)

    Image.fromarray(overlay).save(overlay_path)

    return {
        "original_image_path": str(original_image_path),
        "visit_id": visit_id,
        "pixel_area": area_result["pixel_area"],
        "area_cm2": area_result["area_cm2"],
        "calibration_method": calibration_method,
        "calibration_status": calibration_status,
        "coin_result": coin_result,
        "clinic_calibration_profile": calibration_profile,
        "color_distribution": color_result["color_distribution"],
        "mask_path": str(mask_path),
        "overlay_path": str(overlay_path)
    }
