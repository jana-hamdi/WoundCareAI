# Test plan and execution

## Run the automated tests

From the project root, with the virtual environment activated:

```powershell
python -m pip install pytest
python -m pytest -q
```

The tests in `tests/test_core_pipeline.py` use synthetic masks and mocked model/cloud calls for the full pipeline branches. They are designed to test application logic without uploading an image to Roboflow or requiring the trained checkpoint.

## What the tests cover

- pixel-area counting;
- cm² conversion and invalid scale handling;
- no-calibration behavior;
- doctor calibration on a synthetic rectangular mask;
- empty doctor mask handling;
- coin exclusion mask geometry;
- `none`, `doctor`, and `coin` branches of `analyze_wound_image`;
- unknown calibration mode handling;
- creation of mask and overlay outputs in a temporary test directory.

## What they do not cover

- real U-Net prediction quality;
- real Roboflow detection;
- correctness of the fitted outer coin ellipse;
- whether the coin diameter constant matches the actual coin;
- clinical validity of the area or color results;
- privacy/security of the eventual website.

## Manual smoke tests

Run these existing scripts if present:

```powershell
python -m src.test_coin_measurement
python -m src.test_doctor_calibration
python -m src.test_color_analysis
python -m src.test_exclusion_mask
```

For real end-to-end coin mode, use only a non-identifiable test image while the code calls hosted Roboflow inference:

```powershell
python -c "from src.wound_analysis import analyze_wound_image; print(analyze_wound_image('wound_with_coin.jpeg'))"
```

For doctor mode:

```powershell
python -c "from src.wound_analysis import analyze_wound_image; print(analyze_wound_image('clinic_test.jpeg', calibration_method='doctor', doctor_length_cm=4.0, doctor_width_cm=2.0))"
```

For no calibration:

```powershell
python -c "from src.wound_analysis import analyze_wound_image; print(analyze_wound_image('test_image.jpeg', calibration_method='none'))"
```

Use image paths that actually exist in your local project. Do not commit private or identifiable images.

## Record results

After running tests, record:
- command used;
- pass/fail count;
- Python version;
- PyTorch version and whether CUDA is available;
- any skipped tests and why.

Do not claim the test suite passed until it has actually been run on the project checkout.
