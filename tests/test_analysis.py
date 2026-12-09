
import numpy as np

from src.analysis import (
    calculate_pixel_area,
    calculate_area_cm2,
    analyze_wound_area
)

# Create a black mask of size 100 x 100
mask = np.zeros((100, 100), dtype=np.uint8)

# Create a white rectangle: 20 x 30 pixels
mask[10:30, 15:45] = 255

# Test 1: Pixel area
pixel_area = calculate_pixel_area(mask)

print("Test 1 - Pixel Area")
print("Expected: 600")
print("Actual:", pixel_area)

assert pixel_area == 600

# Test 2: Physical area
area = calculate_area_cm2(
    pixel_area,
    pixels_per_cm_x=50,
    pixels_per_cm_y=50
)

print("\nTest 2 - Area in cm²")
print("Expected: 0.24")
print("Actual:", area)

assert abs(area - 0.24) < 1e-9

# Test 3: Full analysis without calibration
result = analyze_wound_area(mask)

print("\nTest 3 - Without Calibration")
print(result)

assert result["pixel_area"] == 600
assert result["area_cm2"] is None

# Test 4: Full analysis with calibration
result = analyze_wound_area(
    mask,
    pixels_per_cm_x=50,
    pixels_per_cm_y=50
)

print("\nTest 4 - With Calibration")
print(result)

assert abs(result["area_cm2"] - 0.24) < 1e-9

print("\nAll tests passed!")
