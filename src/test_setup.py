
import torch

print("Testing GPU computation...")

device = torch.device("cuda")

a = torch.randn(1000, 1000, device=device)
b = torch.randn(1000, 1000, device=device)

result = a @ b

torch.cuda.synchronize()

print("GPU computation: SUCCESS")
print("Result device:", result.device)
print("GPU memory allocated:",
      round(torch.cuda.memory_allocated() / 1024**2, 2), "MB")


from torch.utils.data import DataLoader
from src.dataset import WoundDataset

print("\nTesting Wound Dataset...")

train_dataset = WoundDataset(
    images_dir="data/raw/co2wounds_v2/split/train",
    masks_dir="data/raw/co2wounds_v2/split/train_anns",
    image_size=512
)

train_loader = DataLoader(
    train_dataset,
    batch_size=4,
    shuffle=True,
    num_workers=0
)

images, masks = next(iter(train_loader))

print("Dataset size:", len(train_dataset))
print("Images shape:", images.shape)
print("Masks shape:", masks.shape)
print("Mask values:", torch.unique(masks).tolist())

assert images.shape == (4, 3, 512, 512)
assert masks.shape == (4, 1, 512, 512)
assert set(torch.unique(masks).tolist()).issubset({0.0, 1.0})

print("Dataset test: SUCCESS")
