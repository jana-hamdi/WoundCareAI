
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from src.dataset import WoundDataset
from src.model import build_model


# =========================
# 1. Configuration
# =========================

ROOT = Path("data/raw/co2wounds_v2/split")

TRAIN_IMAGES = ROOT / "train"
TRAIN_MASKS = ROOT / "train_anns"

VAL_IMAGES = ROOT / "val"
VAL_MASKS = ROOT / "val_anns"

IMAGE_SIZE = 512
BATCH_SIZE = 2
EPOCHS = 10

LEARNING_RATE = 1e-4

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# =========================
# 2. Dice Loss
# =========================

def dice_loss(logits, targets, smooth=1.0):

    probabilities = torch.sigmoid(logits)

    probabilities = probabilities.view(-1)
    targets = targets.view(-1)

    intersection = (probabilities * targets).sum()

    dice = (
        2.0 * intersection + smooth
    ) / (
        probabilities.sum() + targets.sum() + smooth
    )

    return 1.0 - dice


# =========================
# 3. Combined Loss
# =========================

def combined_loss(logits, targets):

    bce = nn.functional.binary_cross_entropy_with_logits(
        logits,
        targets
    )

    dice = dice_loss(logits, targets)

    return bce + dice


# =========================
# 4. Dice and IoU Metrics
# =========================

def calculate_metrics(logits, targets, threshold=0.5):

    predictions = (torch.sigmoid(logits) > threshold).float()

    intersection = (predictions * targets).sum()

    union = (
        predictions.sum()
        + targets.sum()
        - intersection
    )

    dice = (2 * intersection + 1e-7) / (
        predictions.sum() + targets.sum() + 1e-7
    )

    iou = (intersection + 1e-7) / (union + 1e-7)

    return dice.item(), iou.item()


# =========================
# 5. Training Function
# =========================

def train_one_epoch(model, loader, optimizer):

    model.train()

    total_loss = 0.0

    for images, masks in loader:

        images = images.to(DEVICE)
        masks = masks.to(DEVICE)

        optimizer.zero_grad(set_to_none=True)

        logits = model(images)

        loss = combined_loss(logits, masks)

        loss.backward()

        optimizer.step()

        total_loss += loss.item()

    return total_loss / len(loader)


# =========================
# 6. Validation Function
# =========================

@torch.no_grad()
def validate(model, loader):

    model.eval()

    total_loss = 0.0
    total_dice = 0.0
    total_iou = 0.0

    for images, masks in loader:

        images = images.to(DEVICE)
        masks = masks.to(DEVICE)

        logits = model(images)

        loss = combined_loss(logits, masks)

        dice, iou = calculate_metrics(logits, masks)

        total_loss += loss.item()
        total_dice += dice
        total_iou += iou

    count = len(loader)

    return (
        total_loss / count,
        total_dice / count,
        total_iou / count
    )


# =========================
# 7. Main
# =========================

def main():

    print("Device:", DEVICE)

    train_dataset = WoundDataset(
        TRAIN_IMAGES,
        TRAIN_MASKS,
        IMAGE_SIZE
    )

    val_dataset = WoundDataset(
        VAL_IMAGES,
        VAL_MASKS,
        IMAGE_SIZE
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0
    )

    print("Training images:", len(train_dataset))
    print("Validation images:", len(val_dataset))

    model = build_model().to(DEVICE)

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=LEARNING_RATE
    )

    best_dice = -1.0

    checkpoint_dir = Path("models")
    checkpoint_dir.mkdir(exist_ok=True)

    for epoch in range(EPOCHS):

        train_loss = train_one_epoch(
            model,
            train_loader,
            optimizer
        )

        val_loss, val_dice, val_iou = validate(
            model,
            val_loader
        )

        print(
            f"Epoch [{epoch + 1}/{EPOCHS}] "
            f"Train Loss: {train_loss:.4f} | "
            f"Val Loss: {val_loss:.4f} | "
            f"Dice: {val_dice:.4f} | "
            f"IoU: {val_iou:.4f}"
        )

        if val_dice > best_dice:

            best_dice = val_dice

            torch.save(
                model.state_dict(),
                checkpoint_dir / "best_model.pth"
            )

            print("Best model saved!")

    print("\nTraining completed!")
    print("Best Validation Dice:", best_dice)


if __name__ == "__main__":
    main()
