
from pathlib import Path

BASE = Path("data/raw/co2wounds_v2/split")

splits = {
    "train": ("train", "train_anns"),
    "val": ("val", "val_anns"),
}

for split_name, (images_folder, masks_folder) in splits.items():

    images_dir = BASE / images_folder
    masks_dir = BASE / masks_folder

    images = {
        p.stem for p in images_dir.iterdir()
        if p.suffix.lower() in [".jpg", ".jpeg", ".png"]
    }

    masks = {
        p.stem for p in masks_dir.iterdir()
        if p.suffix.lower() == ".png"
    }

    matched = images & masks
    missing_masks = images - masks
    missing_images = masks - images

    print(f"\n=== {split_name.upper()} ===")
    print("Images:", len(images))
    print("Masks:", len(masks))
    print("Matched:", len(matched))
    print("Images without masks:", len(missing_masks))
    print("Masks without images:", len(missing_images))

    if missing_masks:
        print("Missing mask examples:", list(missing_masks)[:5])

    if missing_images:
        print("Missing image examples:", list(missing_images)[:5])

    assert len(images) == len(masks) == len(matched), (
        f"{split_name} split has unmatched files!"
    )

print("\nAll labeled splits validated successfully!")
