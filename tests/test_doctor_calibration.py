
import numpy as np
from src.doctor_calibration import calibrate_with_doctor_measurements

# Create a fake wound mask: 200 pixels wide and 100 pixels high
mask = np.zeros((300, 400), dtype=np.uint8)
mask[50:150, 100:300] = 255

# Doctor's real measurements
result = calibrate_with_doctor_measurements(
    mask=mask,
    wound_length_cm=4,
    wound_width_cm=2
)

print("=== DOCTOR CALIBRATION TEST ===")
print("Pixel area:", result["pixel_area"])
print("Pixels per cm X:", result["pixels_per_cm_x"])
print("Pixels per cm Y:", result["pixels_per_cm_y"])
print("Area in cm²:", result["area_cm2"])
print("Calibration method:", result["calibration_method"])
print("Calibration status:", result["calibration_status"])

# Expected values
assert result["pixel_area"] == 20000
assert result["pixels_per_cm_x"] == 50
assert result["pixels_per_cm_y"] == 50
assert result["area_cm2"] == 8.0

print("\nAll doctor calibration tests passed!")
