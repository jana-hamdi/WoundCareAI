
import torch
import segmentation_models_pytorch as smp


def build_model():

    model = smp.Unet(
        encoder_name="resnet34",
        encoder_weights="imagenet",
        in_channels=3,
        classes=1,
        activation=None,
    )

    return model


if __name__ == "__main__":

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    print("Building U-Net with ResNet34...")
    model = build_model()

    model = model.to(device)
    model.eval()

    print("Model loaded successfully!")
    print("Device:", device)

    dummy_input = torch.randn(1, 3, 512, 512).to(device)

    with torch.no_grad():
        output = model(dummy_input)

    print("Input shape:", dummy_input.shape)
    print("Output shape:", output.shape)
    print("Output device:", output.device)

    print("Model test: SUCCESS")
