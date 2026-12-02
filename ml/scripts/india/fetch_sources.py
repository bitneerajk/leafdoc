"""
LeafDoc v2 – download every image source (free, no accounts needed).

    python scripts/india/fetch_sources.py            # download + unzip all sources
    python scripts/india/fetch_sources.py --inspect  # also print each source's folder tree

Sources (all CC BY 4.0 or similar open licences, see SOURCES.md):
  Mendeley Data zips (Indian crops, herbs, flowers) and TensorFlow Datasets
  (PlantVillage, plus everyday objects / textures / faces for the
  "not a plant" class).

Everything goes to data/raw/<source>/. Re-running skips finished downloads.
"""
import argparse, collections, json, os, shutil, subprocess, sys, time, zipfile
from pathlib import Path

RAW = Path("data/raw")

# Mendeley Data datasets: name -> (dataset id, version)
MENDELEY = {
    "crops15":    ("8fr7grr73p", 1),   # 15 Indian crops, 45 disease + healthy classes (Rajasthan)
    "multicrop":  ("3xd9n7jpc8", 1),   # mango / cashew / jackfruit / tomato leaf diseases
    "rosemari":   ("p3g46cwz7r", 1),   # rose and marigold leaf diseases
    "medleaf":    ("k8m93ft9kk", 2),   # Indian herbs: coriander, mint, curry leaf, fenugreek, betel ...
    "bongflower": ("7ncmjg28y8", 1),   # 9 flowers from fields in West Bengal (marigold, hibiscus, rose ...)
    "inflower":   ("ffysgft2ns", 1),   # Indian-origin flowers from nurseries (10 kinds)
}

# TensorFlow Datasets used for PlantVillage and the "not a plant" class
TFDS = {
    "plant_village": "plant_village",
    "imagenette":    "imagenette/320px-v2",   # everyday objects (no plants)
    "dtd":           "dtd",                   # textures: cloth, bedsheets, walls ...
    "caltech101":    "caltech101",            # objects, animals, people
    "lfw":           "lfw",                   # faces (selfies)
}


def sh(*cmd, check=True):
    print("  $", " ".join(cmd)[:160])
    return subprocess.run(cmd, check=check)


def mendeley_url(ds, ver, tries=10):
    """The public zip link answers with a short-lived signed S3 URL (often 502 at first)."""
    for k in range(tries):
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}", "-m", "120",
                            f"https://data.mendeley.com/public-api/zip/{ds}/download/{ver}"],
                           capture_output=True, text=True).stdout.split(" ", 1)
        if len(r) == 2 and r[1].startswith("http"):
            return r[1].strip()
        wait = 10 + 10 * k
        print(f"    Mendeley answered {r[0]} – retrying in {wait}s")
        time.sleep(wait)
    raise RuntimeError(f"Mendeley dataset {ds} is not downloadable right now")


def fetch_mendeley(name, ds, ver):
    out = RAW / name
    done = out / ".done"
    if done.exists():
        print(f"✅ {name}: already downloaded"); return
    out.mkdir(parents=True, exist_ok=True)
    z = RAW / f"{name}.zip"
    for attempt in range(4):
        try:
            url = mendeley_url(ds, ver)
            sh("curl", "-L", "--fail", "--retry", "5", "-C", "-", "-o", str(z), url)
            break
        except subprocess.CalledProcessError:
            print("    download interrupted – getting a fresh link and resuming")
    else:
        raise RuntimeError(f"could not download {name}")
    extract(z, out)
    z.unlink()
    done.touch()
    print(f"✅ {name}: done")


def extract(z, out):
    """Unzip, including zips nested inside the dataset zip (Mendeley often has them)."""
    with zipfile.ZipFile(z) as f:
        f.extractall(out)
    for _ in range(3):
        inner = [p for p in out.rglob("*") if p.suffix.lower() == ".zip"]
        if not inner:
            break
        for p in inner:
            target = p.with_suffix("")
            try:
                with zipfile.ZipFile(p) as f:
                    f.extractall(target)
                p.unlink()
            except zipfile.BadZipFile:
                print(f"    ⚠️  skipped broken zip {p}")
    for rar in out.rglob("*.rar"):
        sh("unrar", "x", "-o+", str(rar), str(rar.parent) + "/", check=False)
        rar.unlink(missing_ok=True)


def fetch_tfds(name, tfds_name):
    out = RAW / name
    done = out / ".done"
    if done.exists():
        print(f"✅ {name}: already exported"); return
    import tensorflow_datasets as tfds
    from PIL import Image
    try:
        builder = tfds.builder(tfds_name)
        builder.download_and_prepare()
    except Exception as e:                       # one optional source must not stop the run
        print(f"⚠️  {name}: could not download ({e.__class__.__name__}: {e}) – skipped")
        return
    info = builder.info
    feat = info.features["label"] if "label" in info.features else None
    names = getattr(feat, "names", None)          # ClassLabel -> list of names; Text (lfw) -> None
    n = 0
    for split in info.splits:
        for ex in tfds.as_numpy(builder.as_dataset(split=split)):
            img = ex["image"]
            cls = names[int(ex["label"])] if names else "faces"
            d = out / str(cls).replace("/", "_")
            d.mkdir(parents=True, exist_ok=True)
            Image.fromarray(img).convert("RGB").save(d / f"{split}_{n:06d}.jpg", quality=92)
            n += 1
    done.touch()
    print(f"✅ {name}: {n:,} images exported")


IMG = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def inspect():
    """Print every folder that directly holds images, with its image count."""
    lines = []
    for src in sorted(p for p in RAW.iterdir() if p.is_dir()):
        counts = collections.Counter()
        for f in src.rglob("*"):
            if f.suffix.lower() in IMG:
                counts[str(f.parent.relative_to(RAW))] += 1
        lines.append(f"\n## {src.name}: {sum(counts.values()):,} images in {len(counts)} folders")
        for k, v in sorted(counts.items()):
            lines.append(f"{v:7d}  {k}")
    text = "\n".join(lines)
    print(text)
    Path("data/sources_tree.txt").write_text(text, encoding="utf-8")
    print("\n✅ Saved the list to data/sources_tree.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--only", nargs="*", help="limit to these source names")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (ds, ver) in MENDELEY.items():
        if not a.only or name in a.only:
            try:
                fetch_mendeley(name, ds, ver)
            except Exception as e:
                print(f"⚠️  {name}: {e}")
    for name, tname in TFDS.items():
        if not a.only or name in a.only:
            fetch_tfds(name, tname)
    if a.inspect:
        inspect()


if __name__ == "__main__":
    main()
