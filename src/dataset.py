
from pathlib import Path

import torch
from torch.utils.data import Dataset
from PIL import Image
import numpy as np


class WoundDataset(Dataset):

    def __init__(self, images_dir, masks_dir, image_size=512):

        self.images_dir = Path(images_dir)
        self.masks_dir = Path(masks_dir)
        self.image_size = image_size

        self.image_files = sorted([
            p for p in self.images_dir.iterdir()
            if p.suffix.lower() in [".jpg", ".jpeg", ".png"]
        ])

        self.mask_files = []

        for image_path in self.image_files:

            mask_path = self.masks_dir / (image_path.stem + ".png")

            if not mask_path.exists():
                raise FileNotFoundError(
                    f"Missing mask for {image_path.name}"
                )

            self.mask_files.append(mask_path)

    def __len__(self):
        return len(self.image_files)

    def __getitem__(self, index):

        image_path = self.image_files[index]
        mask_path = self.mask_files[index]

        image = Image.open(image_path).convert("RGB")
        mask = Image.open(mask_path).convert("L")

        image = image.resize(
            (self.image_size, self.image_size),
            Image.Resampling.BILINEAR
        )

        mask = mask.resize(
            (self.image_size, self.image_size),
            Image.Resampling.NEAREST
        )

        image = np.array(image, dtype=np.float32) / 255.0

        mean = np.array(
            [0.485, 0.456, 0.406],
            dtype=np.float32
        )

        std = np.array(
            [0.229, 0.224, 0.225],
            dtype=np.float32
        )

        image = (image - mean) / std

        image = torch.from_numpy(image).permute(2, 0, 1)

        mask = np.array(mask)
        mask = (mask > 0).astype(np.float32)
        mask = torch.from_numpy(mask).unsqueeze(0)

        return image, mask
