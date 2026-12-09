
import numpy as np

from src.wound_analysis import create_coin_exclusion_mask

# Simulated image: 640x480
image_size = (640, 480)

# Simulated Roboflow prediction
prediction = {
    "x": 300,
    "y": 200,
    "width": 100,
    "height": 80,
    "confidence": 0.90,
    "class": "1 pound"
}

exclusion_mask = create_coin_exclusion_mask(
    image_size,
    prediction
)

print("=== EXCLUSION MASK TEST ===")
print("Mask shape:", exclusion_mask.shape)
print("Excluded pixels:", np.sum(exclusion_mask))
print("Total pixels:", exclusion_mask.size)
print("Exclusion percentage:",
      round(np.mean(exclusion_mask) * 100, 2), "%")

assert exclusion_mask.shape == (480, 640)
assert exclusion_mask.dtype == bool
assert np.sum(exclusion_mask) > 0

print("\nExclusion mask test passed!")
