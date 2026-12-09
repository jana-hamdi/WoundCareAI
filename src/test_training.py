
import torch
from torch.utils.data import DataLoader

from src.dataset import WoundDataset
from src.model import build_model
from src.train import combined_loss


def main():

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    print("Device:", device)

    dataset = WoundDataset(
        "data/raw/co2wounds_v2/split/train",
        "data/raw/co2wounds_v2/split/train_anns",
        image_size=512
    )

    loader = DataLoader(
        dataset,
        batch_size=2,
        shuffle=True,
        num_workers=0
    )

    images, masks = next(iter(loader))

    images = images.to(device)
    masks = masks.to(device)

    print("Images:", images.shape)
    print("Masks:", masks.shape)

    model = build_model().to(device)
    model.train()

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=1e-4
    )

    optimizer.zero_grad(set_to_none=True)

    outputs = model(images)

    print("Output:", outputs.shape)

    loss = combined_loss(outputs, masks)

    print("Loss:", loss.item())

    loss.backward()

    optimizer.step()

    print("GPU memory allocated:",
          round(torch.cuda.memory_allocated() / 1024**2, 2),
          "MB" if device.type == "cuda" else "")

    print("Training smoke test: SUCCESS")


if __name__ == "__main__":
    main()
