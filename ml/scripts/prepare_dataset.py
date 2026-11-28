"""
LeafDoc – Dataset Preparation
Downloads PlantVillage from Kaggle and creates train/val/test splits.
Usage: python prepare_dataset.py --all
"""

import os, shutil, random, json
from pathlib import Path

RAW_DIR   = Path("data/raw/PlantVillage")
SPLIT_DIR = Path("data/PlantVillage")
SPLITS    = {"train": 0.70, "val": 0.15, "test": 0.15}
IMG_EXTS  = {".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"}
SEED      = 42
random.seed(SEED)


def download():
    print("📥 Downloading PlantVillage from Kaggle...")
    RAW_DIR.parent.mkdir(parents=True, exist_ok=True)
    os.system(f"kaggle datasets download -d emmarex/plantdisease --path {RAW_DIR.parent} --unzip")
    print("✅ Download complete")


def split():
    print("\n📂 Creating train / val / test splits...")
    if not RAW_DIR.exists():
        print(f"❌ Raw data not found at {RAW_DIR}. Run --download first.")
        return

    class_dirs = sorted([d for d in RAW_DIR.iterdir() if d.is_dir()])
    print(f"✅ Found {len(class_dirs)} classes")

    totals = {"train": 0, "val": 0, "test": 0}

    for cls_dir in class_dirs:
        images = sorted([f for f in cls_dir.iterdir() if f.suffix in IMG_EXTS])
        random.shuffle(images)
        n = len(images)
        n_train = int(n * SPLITS["train"])
        n_val   = int(n * SPLITS["val"])
        split_images = {
            "train": images[:n_train],
            "val"  : images[n_train:n_train + n_val],
            "test" : images[n_train + n_val:],
        }
        for split_name, split_imgs in split_images.items():
            dest = SPLIT_DIR / split_name / cls_dir.name
            dest.mkdir(parents=True, exist_ok=True)
            for img in split_imgs:
                shutil.copy2(img, dest / img.name)
            totals[split_name] += len(split_imgs)
        print(f"   {cls_dir.name:<55} train={len(split_images['train'])} val={len(split_images['val'])} test={len(split_images['test'])}")

    total = sum(totals.values())
    print(f"\n✅ Train: {totals['train']:,} | Val: {totals['val']:,} | Test: {totals['test']:,} | Total: {total:,}")

    with open(Path("data") / "dataset_stats.json", "w") as f:
        json.dump({"total": total, **totals, "num_classes": len(class_dirs)}, f, indent=2)


def verify():
    print("\n🔍 Verifying dataset...")
    for split in ["train", "val", "test"]:
        split_path = SPLIT_DIR / split
        if not split_path.exists():
            print(f"  ❌ Missing: {split_path}")
            continue
        counts = {d.name: len(list(d.iterdir())) for d in split_path.iterdir() if d.is_dir()}
        print(f"  ✅ {split}: {sum(counts.values()):,} images across {len(counts)} classes")
    print("✅ Verification complete")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--download", action="store_true")
    p.add_argument("--split",    action="store_true")
    p.add_argument("--verify",   action="store_true")
    p.add_argument("--all",      action="store_true")
    args = p.parse_args()

    if args.download or args.all: download()
    if args.split    or args.all: split()
    if args.verify   or args.all: verify()
    if not any(vars(args).values()):
        print("Usage: python prepare_dataset.py --all")
