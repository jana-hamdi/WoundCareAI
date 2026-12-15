
from unittest.mock import patch

import pytest

from src.ai_service import run_ai_analysis, AIServiceError


MOCK_RESULT = {
    "pixel_area": 1500,
    "area_cm2": 15.0,
    "calibration_method": "coin",
    "calibration_status": "approximate",
    "coin_result": {"pixels_per_cm": 10},
    "color_distribution": {"red": 40, "yellow": 30},
    "mask_path": "outputs/wound_mask.png",
    "overlay_path": "outputs/wound_overlay.png"
}


@patch("src.ai_service.analyze_wound_image")
def test_run_ai_analysis_success(mock_analyze):

    mock_analyze.return_value = MOCK_RESULT

    result = run_ai_analysis("uploads/wound.jpg")

    assert result == MOCK_RESULT
    mock_analyze.assert_called_once_with(
        image_path="uploads/wound.jpg",
        calibration_method="coin",
        doctor_length_cm=None,
        doctor_width_cm=None
    )


@patch("src.ai_service.analyze_wound_image")
def test_run_ai_analysis_with_doctor_calibration(mock_analyze):

    mock_analyze.return_value = MOCK_RESULT

    result = run_ai_analysis(
        image_path="uploads/wound.jpg",
        calibration_method="doctor",
        doctor_length_cm=5,
        doctor_width_cm=3
    )

    assert result == MOCK_RESULT
    mock_analyze.assert_called_once_with(
        image_path="uploads/wound.jpg",
        calibration_method="doctor",
        doctor_length_cm=5,
        doctor_width_cm=3
    )


@patch("src.ai_service.analyze_wound_image")
def test_run_ai_analysis_failure(mock_analyze):

    mock_analyze.side_effect = RuntimeError("Model not found")

    with pytest.raises(AIServiceError, match="Wound analysis failed"):
        run_ai_analysis("uploads/wound.jpg")


@patch("src.ai_service.analyze_wound_image")
def test_run_ai_analysis_invalid_result(mock_analyze):

    mock_analyze.return_value = None

    with pytest.raises(AIServiceError, match="invalid result"):
        run_ai_analysis("uploads/wound.jpg")
