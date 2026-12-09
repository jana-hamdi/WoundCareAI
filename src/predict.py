
from pathlib import Path

import torch
import numpy as np
from PIL import Image

from src.model import build_model


# =========================
# 1. Configuration
# =========================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

MODEL_PATH = Path("models/best_model.pth")

IMAGE_SIZE = 512


# =========================
# 2. Load trained model
# =========================

def load_model():

    model = build_model()

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found: {MODEL_PATH}"
        )

    model.load_state_dict(
        torch.load(
            MODEL_PATH,
            map_location=DEVICE,
            weights_only=True
        )
    )

    model = model.to(DEVICE)
    model.eval()

    return model


# =========================
# 3. Preprocess image
# =========================

def preprocess_image(image_path):

    image = Image.open(image_path).convert("RGB")

    original_size = image.size

    resized_image = image.resize(
        (IMAGE_SIZE, IMAGE_SIZE),
        Image.Resampling.BILINEAR
    )

    image_array = np.array(
        resized_image,
        dtype=np.float32
    ) / 255.0

    mean = np.array(
        [0.485, 0.456, 0.406],
        dtype=np.float32
    )

    std = np.array(
        [0.229, 0.224, 0.225],
        dtype=np.float32
    )

    image_array = (image_array - mean) / std

    image_tensor = torch.from_numpy(
        image_array
    ).permute(2, 0, 1).unsqueeze(0)

    image_tensor = image_tensor.to(DEVICE)

    return image_tensor, original_size


# =========================
# 4. Predict wound mask
# =========================

@torch.no_grad()
def predict(image_path):

    model = load_model()

    image_tensor, original_size = preprocess_image(
        image_path
    )

    logits = model(image_tensor)

    probabilities = torch.sigmoid(logits)

    predicted_mask = (
        probabilities > 0.5
    ).float()

    mask = predicted_mask.squeeze().cpu().numpy()

    # Convert binary mask to visible black/white image
    mask = (mask * 255).astype(np.uint8)

    # Resize mask back to original image dimensions
    mask_image = Image.fromarray(mask)

    mask_image = mask_image.resize(
        original_size,
        Image.Resampling.NEAREST
    )

    return mask_image


# =========================
# 5. Test prediction
# =========================

if __name__ == "__main__":

    image_path = input(
        "Enter wound image path: "
    ).strip().strip('"')

    print("Loading trained model...")

    result_mask = predict(image_path)

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "predicted_mask.png"

    result_mask.save(output_path)

    print("\nPrediction completed!")
    print("Device:", DEVICE)
    print("Saved mask:", output_path)
