
from pathlib import Path
from collections import Counter

DATASET_DIR = Path("data/raw/co2wounds_v2")

def inspect_dataset():
    if not DATASET_DIR.exists():
        print(f"Dataset folder not found: {DATASET_DIR}")
        return

    print("\n=== Dataset Inspection ===\n")

    for folder in sorted(DATASET_DIR.iterdir()):
        if folder.is_dir():
            files = [f for f in folder.rglob("*") if f.is_file()]

            extensions = Counter(
                f.suffix.lower() for f in files
            )

            print(f"\nFolder: {folder.name}")
            print(f"Total files: {len(files)}")
            print("Extensions:", dict(extensions))

            print("Sample files:")
            for file in files[:5]:
                print(" -", file.name)

if __name__ == "__main__":
    inspect_dataset()
