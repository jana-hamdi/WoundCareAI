import numpy as np
import pytest
from PIL import Image

from src.analysis import calculate_pixel_area, calculate_area_cm2, analyze_wound_area
from src.doctor_calibration import calibrate_with_doctor_measurements
from src.wound_analysis import create_coin_exclusion_mask
import src.wound_analysis as pipeline


def test_pixel_area_counts_nonzero_pixels():
    mask = np.zeros((20, 30), dtype=np.uint8)
    mask[2:7, 4:10] = 255
    assert calculate_pixel_area(mask) == 30


def test_area_cm2_uses_x_and_y_scale():
    assert calculate_area_cm2(200, 10, 10) == pytest.approx(2.0)
    assert calculate_area_cm2(200, 20, 10) == pytest.approx(1.0)


def test_area_without_calibration_returns_none():
    mask = np.zeros((10, 10), dtype=np.uint8)
    mask[1:4, 1:4] = 255
    result = analyze_wound_area(mask)
    assert result["pixel_area"] == 9
    assert result["area_cm2"] is None
    assert result["calibration_available"] is False


def test_area_rejects_nonpositive_scale():
    with pytest.raises(ValueError):
        calculate_area_cm2(100, 0, 10)


def test_doctor_calibration_synthetic_mask():
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[10:30, 20:60] = 255  # 40 px by 20 px = 800 px
    result = calibrate_with_doctor_measurements(
        mask, wound_length_cm=4.0, wound_width_cm=2.0
    )
    assert result["pixel_area"] == 800
    assert result["pixels_per_cm_x"] == pytest.approx(10.0)
    assert result["pixels_per_cm_y"] == pytest.approx(10.0)
    assert result["area_cm2"] == pytest.approx(8.0)
    assert result["calibration_method"] == "doctor_measurement"
    assert result["calibration_status"] == "approximate"


def test_doctor_calibration_rejects_empty_mask():
    with pytest.raises(ValueError, match="empty"):
        calibrate_with_doctor_measurements(
            np.zeros((20, 20), dtype=np.uint8), 2.0, 1.0
        )


def test_coin_exclusion_mask_bounds_and_shape():
    prediction = {"x": 50, "y": 40, "width": 20, "height": 10}
    exclusion = create_coin_exclusion_mask((100, 80), prediction)
    assert exclusion.shape == (80, 100)
    assert exclusion.dtype == bool
    assert exclusion[40, 50]
    assert not exclusion[0, 0]


def _prepare_pipeline_case(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    image = np.full((40, 50, 3), 120, dtype=np.uint8)
    image[:, :, 0] = 180
    mask = np.zeros((40, 50), dtype=np.uint8)
    mask[10:30, 10:30] = 255

    monkeypatch.setattr(pipeline, "predict", lambda _path: Image.fromarray(mask))
    return image, mask


def test_pipeline_none_calibration(monkeypatch, tmp_path):
    image, mask = _prepare_pipeline_case(monkeypatch, tmp_path)
    image_path = tmp_path / "sample.png"
    Image.fromarray(image).save(image_path)

    result = pipeline.analyze_wound_image(
        image_path, calibration_method="none"
    )

    assert result["pixel_area"] == int(np.count_nonzero(mask))
    assert result["area_cm2"] is None
    assert result["calibration_method"] == "none"
    assert result["calibration_status"] == "not_available"
    assert (tmp_path / result["mask_path"]).exists()
    assert (tmp_path / result["overlay_path"]).exists()


def test_pipeline_doctor_calibration(monkeypatch, tmp_path):
    image, _ = _prepare_pipeline_case(monkeypatch, tmp_path)
    image_path = tmp_path / "clinic.png"
    Image.fromarray(image).save(image_path)

    result = pipeline.analyze_wound_image(
        image_path,
        calibration_method="doctor",
        doctor_length_cm=2.0,
        doctor_width_cm=2.0,
    )

    assert result["area_cm2"] is not None
    assert result["area_cm2"] >= 0
    assert result["calibration_method"] == "doctor"
    assert result["calibration_status"] == "approximate"


def test_pipeline_coin_calibration_with_mocked_cloud_calls(monkeypatch, tmp_path):
    image, _ = _prepare_pipeline_case(monkeypatch, tmp_path)
    image_path = tmp_path / "home.png"
    Image.fromarray(image).save(image_path)

    prediction = {
        "x": 5, "y": 5, "width": 4, "height": 4,
        "confidence": 0.95, "class": "1 pound"
    }
    fake_coin_result = {"pixels_per_cm": 10.0}

    monkeypatch.setattr(pipeline, "detect_coin", lambda _path: prediction)
    monkeypatch.setattr(
        pipeline, "measure_coin", lambda *_args, **_kwargs: fake_coin_result
    )

    result = pipeline.analyze_wound_image(
        image_path, calibration_method="coin"
    )

    assert result["area_cm2"] is not None
    assert result["calibration_method"] == "coin"
    assert result["calibration_status"] == "approximate"
    assert result["coin_result"] == fake_coin_result


def test_pipeline_rejects_unknown_calibration(monkeypatch, tmp_path):
    image, _ = _prepare_pipeline_case(monkeypatch, tmp_path)
    image_path = tmp_path / "sample.png"
    Image.fromarray(image).save(image_path)

    with pytest.raises(ValueError, match="Unknown calibration"):
        pipeline.analyze_wound_image(image_path, calibration_method="unknown")
