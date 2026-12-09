
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

BASE = Path("data/raw/co2wounds_v2")

images_dir = BASE / "imgs"
masks_dir = BASE / "masks"

image_files = sorted([
    p for p in images_dir.iterdir()
    if p.suffix.lower() in [".jpg", ".jpeg", ".png"]
])

matched = []

for img_path in image_files:
    mask_path = masks_dir / (img_path.stem + ".png")

    if mask_path.exists():
        matched.append((img_path, mask_path))

print("Matched pairs:", len(matched))

# Display first 4 samples
samples = matched[:4]

fig, axes = plt.subplots(
    len(samples), 3,
    figsize=(12, 4 * len(samples))
)

for i, (img_path, mask_path) in enumerate(samples):

    image = np.array(Image.open(img_path).convert("RGB"))
    mask = np.array(Image.open(mask_path))

    binary_mask = (mask > 0).astype(np.uint8)

    overlay = image.copy()
    overlay[binary_mask == 1] = (
        0.5 * overlay[binary_mask == 1]
        + 0.5 * np.array([0, 255, 0])
    ).astype(np.uint8)

    axes[i, 0].imshow(image)
    axes[i, 0].set_title(img_path.name)

    axes[i, 1].imshow(binary_mask, cmap="gray")
    axes[i, 1].set_title("Ground Truth Mask")

    axes[i, 2].imshow(overlay)
    axes[i, 2].set_title("Overlay")

    for ax in axes[i]:
        ax.axis("off")

plt.tight_layout()
plt.show()
