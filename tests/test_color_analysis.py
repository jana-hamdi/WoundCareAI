
import numpy as np

from src.color_analysis import analyze_color_distribution


# Create a 100 x 100 RGB image
image = np.zeros((100, 100, 3), dtype=np.uint8)

# Create a mask covering the whole image
mask = np.ones((100, 100), dtype=np.uint8) * 255

# 25% red
image[0:50, 0:50] = [255, 0, 0]

# 25% yellow
image[0:50, 50:100] = [255, 255, 0]

# 25% dark
image[50:100, 0:50] = [20, 20, 20]

# 25% other (blue)
image[50:100, 50:100] = [0, 0, 255]


result = analyze_color_distribution(image, mask)

print("=== COLOR ANALYSIS TEST ===")
print("Total pixels:", result["total_wound_pixels"])

for name, values in result["color_distribution"].items():
    print(
        f"{name}: "
        f"{values['pixels']} pixels | "
        f"{values['percentage']}%"
    )

# Expected percentages
expected = {
    "red_pink": 25.0,
    "yellow": 25.0,
    "dark": 25.0,
    "other": 25.0
}

for name, percentage in expected.items():
    actual = result["color_distribution"][name]["percentage"]
    assert actual == percentage, (
        f"{name}: expected {percentage}, got {actual}"
    )

print("\nAll color analysis tests passed!")
