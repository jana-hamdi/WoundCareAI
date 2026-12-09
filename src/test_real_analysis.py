
from pathlib import Path

import numpy as np
from PIL import Image

from src.predict import predict
from src.analysis import analyze_wound_area
from src.color_analysis import analyze_color_distribution


image_path = input("Enter wound image path: ").strip().strip('"')

if not Path(image_path).exists():
    raise FileNotFoundError(f"Image not found: {image_path}")

print("\n1. Loading image...")
image = Image.open(image_path).convert("RGB")
image_array = np.array(image)

print("Image size:", image.size)

print("\n2. Predicting wound mask...")
mask_image = predict(image_path)
mask_array = np.array(mask_image)

print("Mask size:", mask_image.size)

print("\n3. Calculating wound area...")
area_result = analyze_wound_area(mask_array)

print("\n4. Analyzing wound colors...")
color_result = analyze_color_distribution(
    image_array,
    mask_array
)

# Save outputs
output_dir = Path("outputs")
output_dir.mkdir(exist_ok=True)

mask_path = output_dir / "real_wound_mask.png"
overlay_path = output_dir / "real_wound_overlay.png"

mask_image.save(mask_path)

# Create a red overlay to visualize the predicted wound
overlay = image_array.copy()
wound_pixels = mask_array > 0

red = np.array([255, 0, 0], dtype=np.uint8)

overlay[wound_pixels] = (
    0.6 * overlay[wound_pixels] +
    0.4 * red
).astype(np.uint8)

Image.fromarray(overlay).save(overlay_path)

# Print results
print("\n========== WOUND ANALYSIS ==========")

print("Pixel Area:", area_result["pixel_area"], "pixels")

print("\nColor Distribution:")

for name, values in color_result["color_distribution"].items():
    print(
        f"{name}: {values['percentage']}% "
        f"({values['pixels']} pixels)"
    )

print("\nSaved files:")
print("Mask:", mask_path)
print("Overlay:", overlay_path)

print("\nAnalysis completed!")
