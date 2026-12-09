
from pathlib import Path
from collections import Counter
import json

from PIL import Image

ROOT = Path("data/raw/co2wounds_v2")
IMGS = ROOT / "imgs"
MASKS = ROOT / "masks"
SPLIT = ROOT / "split"
ANNOTATIONS = ROOT / "annotations" / "annotations.json"


def main():
    # 1. Compare image and mask filenames
    image_files = {
        p.stem: p
        for p in IMGS.iterdir()
        if p.is_file() and p.suffix.lower() in [".jpg", ".jpeg", ".png"]
    }

    mask_files = {
        p.stem: p
        for p in MASKS.iterdir()
        if p.is_file() and p.suffix.lower() == ".png"
    }

    matched = set(image_files) & set(mask_files)
    images_without_masks = set(image_files) - set(mask_files)
    masks_without_images = set(mask_files) - set(image_files)

    print("\n=== IMAGE / MASK MATCHING ===")
    print("Images:", len(image_files))
    print("Masks:", len(mask_files))
    print("Matched pairs:", len(matched))
    print("Images without masks:", len(images_without_masks))
    print("Masks without images:", len(masks_without_images))

    print("\nImages without masks (first 10):")
    print(sorted(images_without_masks)[:10])

    print("\nMasks without images (first 10):")
    print(sorted(masks_without_images)[:10])

    # 2. Inspect image and mask dimensions and mask values
    print("\n=== SAMPLE IMAGE / MASK DETAILS ===")

    for name in sorted(matched)[:5]:
        image_path = image_files[name]
        mask_path = mask_files[name]

        with Image.open(image_path) as img, Image.open(mask_path) as mask:
            print(f"\n{name}")
            print("Image size:", img.size, "| mode:", img.mode)
            print("Mask size:", mask.size, "| mode:", mask.mode)

            mask_values = Counter(mask.convert("L").getdata())
            print("Mask values:", mask_values.most_common(10))

    # 3. Inspect split folder
    print("\n=== SPLIT FOLDER ===")

    if SPLIT.exists():
        for folder in sorted(SPLIT.iterdir()):
            if folder.is_dir():
                files = [p for p in folder.rglob("*") if p.is_file()]
                print(f"{folder.name}: {len(files)} files")
            else:
                print("File:", folder.name)

    # 4. Inspect annotations JSON structure
    print("\n=== ANNOTATIONS JSON ===")

    if ANNOTATIONS.exists():
        with ANNOTATIONS.open("r", encoding="utf-8") as f:
            data = json.load(f)

        print("Top-level type:", type(data).__name__)

        if isinstance(data, dict):
            print("Top-level keys:", list(data.keys())[:20])

            for key, value in list(data.items())[:3]:
                print(
                    f"Key: {key}, "
                    f"Value type: {type(value).__name__}"
                )

                if isinstance(value, list):
                    print("First item:", value[:1])
                elif isinstance(value, dict):
                    print("Nested keys:", list(value.keys())[:10])

        elif isinstance(data, list):
            print("Number of items:", len(data))
            print("First item:", data[:1])


if __name__ == "__main__":
    main()
