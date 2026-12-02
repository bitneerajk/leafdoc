"""
LeafDoc v2 – build the training folders from the downloaded sources.

    python scripts/india/build_dataset.py                    # uses scripts/india/class_map.json
    python scripts/india/build_dataset.py --dry-run          # only print what each class gets

For every rule in class_map.json the images of the matching source folders go
to one LeafDoc class (labels look like "Rice___Brown_spot"). The script then
  * drops exact duplicate photos (the same image is in several datasets),
  * caps each class at `max_per_class` (balanced, random but repeatable),
  * resizes so the longest side is at most 320 px (faster training, the
    model sees 224 px anyway),
  * splits 70 / 15 / 15 into data/LeafDocV2/{train,val,test}/<class>/,
    stratified per class with seed 42.

class_map.json format:
  {"max_per_class": 1200, "min_per_class": 60,
   "rules": [ {"source": "crops15", "match": "Rice/Brown*", "label": "Rice___Brown_spot"},
              {"source": "plant_village", "match": "*", "label": "{folder}"}, ...],
   "exclude": [ {"source": "caltech101", "match": "*lotus*"} ]}
`match` is a case-insensitive glob on the image folder path relative to the source;
"{folder}" in a label means "the folder's own name".
"""
import argparse, collections, fnmatch, hashlib, json, random, re
from pathlib import Path
from PIL import Image, ImageOps

RAW  = Path("data/raw")
OUT  = Path("data/LeafDocV2")
IMG  = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
SEED = 42
SPLIT = (0.70, 0.15, 0.15)
MAX_SIDE = 320
LABEL_RE = re.compile(r"^[A-Za-z0-9(),_ \-]+___[A-Za-z0-9(),_ \-]+$")


def label_key(label):
    """'Corn_(maize)___Common_rust_' and 'Corn___Common_rust' -> 'corn___common_rust'."""
    return re.sub(r"_?\([^)]*\)", "", label).rstrip("_").lower()


# PlantVillage names exactly as the database uses them (TFDS shortens six of them)
CANONICAL = {label_key(l): l for l in json.loads(
    (Path(__file__).with_name("plantvillage_labels.json")).read_text())}


def folder_images(source):
    by_folder = collections.defaultdict(list)
    root = RAW / source
    for f in root.rglob("*"):
        if f.suffix.lower() in IMG and f.is_file():
            by_folder[f.parent.relative_to(root).as_posix()].append(f)
    return by_folder


def matches(path, pattern):
    return fnmatch.fnmatch(path.lower(), pattern.lower())


def collect(cmap):
    sources = sorted({r["source"] for r in cmap["rules"]})
    excludes = cmap.get("exclude", [])
    per_class = collections.defaultdict(list)
    used = set()
    for src in sources:
        if not (RAW / src).is_dir():
            print(f"⚠️  source {src} not downloaded – its rules are skipped")
            continue
        folders = folder_images(src)
        for folder, files in sorted(folders.items()):
            if any(e["source"] == src and matches(folder, e["match"]) for e in excludes):
                continue
            if not any(r["source"] == src and matches(folder, r["match"]) for r in cmap["rules"]):
                print(f"   ⚠️  no rule for {src}/{folder} ({len(files)} photos) – not used")
            for rule in cmap["rules"]:
                if rule["source"] == src and matches(folder, rule["match"]):
                    label = rule["label"].replace("{folder}", Path(folder).name)
                    if rule.get("canonical"):
                        label = CANONICAL.get(label_key(label), label)
                    if not LABEL_RE.match(label):
                        raise SystemExit(f"bad label {label!r} from rule {rule}")
                    per_class[label].extend(files)
                    used.add((src, folder))
                    break               # first matching rule wins
    return per_class, used


def dedupe(per_class):
    seen, dropped = {}, 0
    out = collections.defaultdict(list)
    for label in sorted(per_class):
        for f in per_class[label]:
            h = hashlib.md5(f.read_bytes()).hexdigest()
            if h in seen:
                dropped += 1
                continue
            seen[h] = label
            out[label].append(f)
    print(f"✅ Removed {dropped:,} duplicate photos")
    return out


def save_resized(src, dst):
    try:
        img = Image.open(src)
        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        img.save(dst, "JPEG", quality=92)
        return True
    except Exception as e:
        print(f"   skipped unreadable {src}: {e}")
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", default="scripts/india/class_map.json")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cmap = json.loads(Path(a.map).read_text(encoding="utf-8"))
    max_n, min_n = cmap.get("max_per_class", 1200), cmap.get("min_per_class", 60)

    per_class, used = collect(cmap)
    per_class = dedupe(per_class)

    rng = random.Random(SEED)
    plan = {}
    for label, files in sorted(per_class.items()):
        files = sorted(files)
        rng.shuffle(files)
        if len(files) < min_n:
            print(f"⚠️  {label}: only {len(files)} photos (< {min_n}) – class dropped")
            continue
        plan[label] = files[:cmap.get("max_override", {}).get(label, max_n)]

    print(f"\n{'class':60s} photos")
    for label, files in plan.items():
        print(f"{label:60s} {len(files):6d}")
    print(f"\n✅ {len(plan)} classes, {sum(map(len, plan.values())):,} photos")
    if a.dry_run:
        return

    if OUT.exists():
        import shutil; shutil.rmtree(OUT)
    counts = collections.Counter()
    for label, files in plan.items():
        n_tr = int(len(files) * SPLIT[0]); n_va = int(len(files) * SPLIT[1])
        for k, f in enumerate(files):
            split = "train" if k < n_tr else "val" if k < n_tr + n_va else "test"
            d = OUT / split / label
            d.mkdir(parents=True, exist_ok=True)
            if save_resized(f, d / f"{k:05d}.jpg"):
                counts[split] += 1
        print(f"   {label}: {len(files)}")
    labels = sorted(plan)
    stats = {"total": sum(counts.values()), **counts, "num_classes": len(labels), "class_names": labels,
             "per_class": {l: len(plan[l]) for l in labels}}
    (OUT.parent / "dataset_v2_stats.json").write_text(json.dumps(stats, indent=2))
    print(f"✅ Written to {OUT}: {dict(counts)}")


if __name__ == "__main__":
    main()
