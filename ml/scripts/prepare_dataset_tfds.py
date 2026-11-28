"""
LeafDoc – Dataset preparation from TensorFlow Datasets (no Kaggle account needed)

TFDS 'plant_village' = 54,303 leaf images, 38 classes (one 'train' split, ~828 MB).
This script writes   data/PlantVillage/{train,val,test}/<class>/<n>.jpg
(70 / 15 / 15 split, stratified per class, seed 42) which is exactly the layout
train.py expects.

Usage (Google Colab or any machine with tensorflow-datasets):
    pip install tensorflow-datasets importlib_resources pillow
    python prepare_dataset_tfds.py
"""
import json, random
from pathlib import Path
import numpy as np
try:
    import importlib_resources  # noqa: F401  (needed by tensorflow-datasets on newer Python)
except ImportError:
    raise SystemExit("Missing package. Run: pip install importlib_resources tensorflow-datasets")
import tensorflow_datasets as tfds
from PIL import Image

OUT   = Path("data/PlantVillage")
SPLIT = {"train": 0.70, "val": 0.15, "test": 0.15}
SEED  = 42


def main():
    ds, info = tfds.load("plant_village", split="train", with_info=True, as_supervised=True)
    names = info.features["label"].names
    print(f"✅ {info.splits['train'].num_examples:,} images, {len(names)} classes")

    # 1) collect (class -> list of dataset indices)
    per_class = {i: [] for i in range(len(names))}
    labels = [int(l) for _, l in tfds.as_numpy(ds)]
    for idx, l in enumerate(labels):
        per_class[l].append(idx)

    # 2) assign each index to a split, stratified by class
    rng = random.Random(SEED)
    assign = {}
    for cls, idxs in per_class.items():
        rng.shuffle(idxs)
        n_tr = int(len(idxs) * SPLIT["train"]); n_va = int(len(idxs) * SPLIT["val"])
        for k, i in enumerate(idxs):
            assign[i] = "train" if k < n_tr else "val" if k < n_tr + n_va else "test"

    # 3) write the JPEGs
    counts = {"train": 0, "val": 0, "test": 0}
    for idx, (img, lab) in enumerate(tfds.as_numpy(ds)):
        sp = assign[idx]; cname = names[int(lab)]
        d = OUT / sp / cname; d.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img).save(d / f"{idx:05d}.jpg", quality=95)
        counts[sp] += 1
        if idx % 5000 == 0: print(f"   {idx:,} written")
    Path("data").mkdir(exist_ok=True)
    json.dump({"total": sum(counts.values()), **counts, "num_classes": len(names), "class_names": names},
              open("data/dataset_stats.json", "w"), indent=2)
    print("✅ Done:", counts)

    # 4) tell the user if the class names differ from the seeded DB labels
    try:
        import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
        from app.services.model_service import CLASS_LABELS
        missing = sorted(set(names) ^ set(CLASS_LABELS))
        print("✅ Class names match the database seed" if not missing
              else f"⚠️  {len(missing)} class names differ from backend CLASS_LABELS / seed.py: {missing[:6]} ...")
    except Exception:
        pass


if __name__ == "__main__":
    main()
