
from pathlib import Path

import torch
import matplotlib.pyplot as plt
import numpy as np

from src.dataset import WoundDataset
from src.model import build_model


# 1. Settings
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

CHECKPOINT = Path("models/best_model.pth")

dataset = WoundDataset(
    "data/raw/co2wounds_v2/split/val",
    "data/raw/co2wounds_v2/split/val_anns",
    image_size=512
)


# 2. Load trained model
model = build_model().to(DEVICE)

model.load_state_dict(
    torch.load(CHECKPOINT, map_location=DEVICE)
)

model.eval()


# 3. Image normalization values
mean = np.array([0.485, 0.456, 0.406])
std = np.array([0.229, 0.224, 0.225])


# 4. Select validation samples
sample_indices = [0, 10, 20, 30, 40]


# 5. Generate predictions
output_dir = Path("outputs/predictions")
output_dir.mkdir(parents=True, exist_ok=True)

for index in sample_indices:

    image, true_mask = dataset[index]

    input_tensor = image.unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        logits = model(input_tensor)
        probabilities = torch.sigmoid(logits)

    predicted_mask = (
        probabilities[0, 0] > 0.5
    ).cpu().numpy()

    true_mask = true_mask[0].numpy()

    # Restore original image colors
    original = image.permute(1, 2, 0).numpy()
    original = (original * std) + mean
    original = np.clip(original, 0, 1)

    # Calculate Dice for this image
    intersection = np.logical_and(
        predicted_mask, true_mask > 0
    ).sum()

    dice = (
        2 * intersection + 1e-7
    ) / (
        predicted_mask.sum() + (true_mask > 0).sum() + 1e-7
    )

    # Display results
    fig, axes = plt.subplots(1, 4, figsize=(16, 5))

    axes[0].imshow(original)
    axes[0].set_title("Original Image")

    axes[1].imshow(true_mask, cmap="gray")
    axes[1].set_title("Ground Truth")

    axes[2].imshow(predicted_mask, cmap="gray")
    axes[2].set_title("Prediction")

    axes[3].imshow(original)
    axes[3].imshow(
        predicted_mask,
        cmap="Reds",
        alpha=0.4
    )
    axes[3].set_title(f"Overlay | Dice: {dice:.3f}")

    for ax in axes:
        ax.axis("off")

    plt.tight_layout()

    save_path = output_dir / f"prediction_{index}.png"
    plt.savefig(save_path, dpi=150)
    plt.show()
    plt.close()

    print(f"Image {index} | Dice: {dice:.4f}")
    print(f"Saved: {save_path}")
