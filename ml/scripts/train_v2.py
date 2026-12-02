"""
LeafDoc v2 – train MobileNetV2 on PlantVillage + Indian crops, herbs, flowers
and a "not a plant" class.

    python scripts/train_v2.py
    LEAFDOC_EPOCHS_P1=6 LEAFDOC_EPOCHS_P2=6 python scripts/train_v2.py

Differences from train.py (v1):
  * tf.data input pipeline (parallel decode + prefetch) instead of
    ImageDataGenerator – several times faster on Colab's free T4.
  * Number of classes is read from the data folders.
  * Class weights, because the new classes have fewer photos than PlantVillage.
  * Same preprocessing as the API: RGB, resize to 224, divide by 255.
  * Checkpoints after every epoch, so a Colab reset can resume
    (LEAFDOC_RESUME=1).
"""
import os, json, time, math, warnings
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
warnings.filterwarnings("ignore")

from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.applications import MobileNetV2

CFG = {
    "data_dir":  os.getenv("LEAFDOC_DATA_DIR", "data/LeafDocV2"),
    "model_dir": "models", "log_dir": "logs", "plot_dir": "plots",
    "img_size":  224,
    "batch":     64,
    "epochs_p1": int(os.getenv("LEAFDOC_EPOCHS_P1", 6)),
    "epochs_p2": int(os.getenv("LEAFDOC_EPOCHS_P2", 6)),
    "lr_p1": 1e-3, "lr_p2": 2e-5,
    "unfreeze_at": 100,
    "dropout": 0.3, "dense_units": 256,
    "label_smoothing": 0.05,
    "seed": 42,
}
AUTOTUNE = tf.data.AUTOTUNE


# ── Data ──────────────────────────────────────────────────────────────────────
def list_split(split, labels=None):
    root = Path(CFG["data_dir"]) / split
    if labels is None:
        labels = sorted(d.name for d in root.iterdir() if d.is_dir())
    paths, ys = [], []
    for i, lab in enumerate(labels):
        for f in sorted((root / lab).glob("*.jpg")):
            paths.append(str(f)); ys.append(i)
    return labels, np.array(paths), np.array(ys, dtype=np.int32)


def decode(path, size):
    img = tf.io.decode_jpeg(tf.io.read_file(path), channels=3)
    img = tf.image.resize(img, (size, size), method="bilinear")
    return tf.cast(img, tf.float32) / 255.0


def augment(img):
    img = tf.image.random_flip_left_right(img)
    img = tf.image.random_flip_up_down(img)
    img = tf.image.random_brightness(img, 0.15)
    img = tf.image.random_contrast(img, 0.8, 1.2)
    img = tf.image.random_saturation(img, 0.8, 1.2)
    # random zoom/crop: take 80–100 % of the image, back to full size
    size = CFG["img_size"]
    scale = tf.random.uniform([], 0.8, 1.0)
    crop = tf.cast(scale * size, tf.int32)
    img = tf.image.random_crop(img, (crop, crop, 3))
    img = tf.image.resize(img, (size, size))
    return tf.clip_by_value(img, 0.0, 1.0)


def make_ds(paths, ys, n_classes, training):
    size = CFG["img_size"]
    ds = tf.data.Dataset.from_tensor_slices((paths, ys))
    if training:
        ds = ds.shuffle(len(paths), seed=CFG["seed"], reshuffle_each_iteration=True)
    ds = ds.map(lambda p, y: (decode(p, size), y), num_parallel_calls=AUTOTUNE)
    if training:
        ds = ds.map(lambda x, y: (augment(x), y), num_parallel_calls=AUTOTUNE)
    ds = ds.map(lambda x, y: (x, tf.one_hot(y, n_classes)), num_parallel_calls=AUTOTUNE)
    return ds.batch(CFG["batch"]).prefetch(AUTOTUNE)


# ── Model ─────────────────────────────────────────────────────────────────────
def build_model(n_classes):
    size = CFG["img_size"]
    base = MobileNetV2(input_shape=(size, size, 3), include_top=False, weights="imagenet")
    base.trainable = False
    inputs = layers.Input(shape=(size, size, 3))
    x = base(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(CFG["dense_units"], activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(CFG["dropout"])(x)
    outputs = layers.Dense(n_classes, activation="softmax", dtype="float32")(x)
    return Model(inputs, outputs, name="LeafDoc_v2_MobileNetV2"), base


def compile_model(model, lr):
    model.compile(
        optimizer=tf.keras.optimizers.Adam(lr),
        loss=tf.keras.losses.CategoricalCrossentropy(label_smoothing=CFG["label_smoothing"]),
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3")],
    )


def callbacks(phase):
    md = Path(CFG["model_dir"])
    return [
        tf.keras.callbacks.ModelCheckpoint(str(md / f"v2_best_phase{phase}.keras"),
                                           monitor="val_accuracy", save_best_only=True, verbose=1),
        tf.keras.callbacks.ModelCheckpoint(str(md / f"v2_last_phase{phase}.keras"), verbose=0),
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=3, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2, min_lr=1e-7),
        tf.keras.callbacks.CSVLogger(str(Path(CFG["log_dir"]) / f"v2_phase{phase}.csv"), append=True),
    ]


def class_weights(ys, n):
    counts = np.bincount(ys, minlength=n).astype(float)
    w = counts.sum() / (n * np.maximum(counts, 1))
    w = np.clip(w, 0.5, 4.0)            # keep weights moderate
    return {i: float(w[i]) for i in range(n)}


# ── Evaluation and plots ──────────────────────────────────────────────────────
def evaluate(model, test_ds, y_true, labels):
    from sklearn.metrics import classification_report
    probs = model.predict(test_ds, verbose=1)
    y_pred = probs.argmax(1)
    acc = float((y_pred == y_true).mean())
    report = classification_report(y_true, y_pred, target_names=labels, digits=3, output_dict=True)
    Path(CFG["log_dir"], "v2_classification_report.json").write_text(json.dumps(report, indent=2))
    print(classification_report(y_true, y_pred, target_names=labels, digits=3))
    # accuracy on the new (non-PlantVillage) classes, reported separately
    pv = set(json.loads(Path("scripts/india/plantvillage_labels.json").read_text()))
    new_idx = [i for i, l in enumerate(labels) if l not in pv]
    mask = np.isin(y_true, new_idx)
    new_acc = float((y_pred[mask] == y_true[mask]).mean()) if mask.any() else None
    print(f"\n✅ Test accuracy: {acc*100:.2f}%   (new classes only: {new_acc*100:.2f}%)" if new_acc is not None
          else f"\n✅ Test accuracy: {acc*100:.2f}%")
    return acc, new_acc, y_pred, probs


def plot_history(hists):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("LeafDoc v2 training history", fontweight="bold")
    for ax, m in zip(axes, ["accuracy", "loss"]):
        offset = 0
        for i, h in enumerate(hists, 1):
            if not h: continue
            e = range(offset + 1, offset + len(h.history[m]) + 1)
            ax.plot(e, h.history[m], "-o", ms=3, label=f"Train P{i}")
            ax.plot(e, h.history[f"val_{m}"], "--s", ms=3, label=f"Val P{i}")
            offset += len(h.history[m])
        ax.set_title(m.capitalize()); ax.set_xlabel("Epoch"); ax.grid(alpha=0.3); ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(Path(CFG["plot_dir"]) / "v2_training_history.png", dpi=150, bbox_inches="tight")
    plt.close()


def plot_per_class(report, labels):
    f1 = [report[l]["f1-score"] for l in labels]
    order = np.argsort(f1)
    fig, ax = plt.subplots(figsize=(10, max(8, len(labels) * 0.18)))
    ax.barh([labels[i].replace("___", " – ").replace("_", " ")[:48] for i in order], [f1[i] for i in order],
            color="#2D8A2D")
    ax.set_xlim(0, 1); ax.set_xlabel("F1-score on test set"); ax.tick_params(axis="y", labelsize=6)
    ax.set_title("LeafDoc v2 – F1-score per class", fontweight="bold")
    plt.tight_layout()
    plt.savefig(Path(CFG["plot_dir"]) / "v2_per_class_f1.png", dpi=150, bbox_inches="tight")
    plt.close()


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    t0 = time.time()
    tf.random.set_seed(CFG["seed"]); np.random.seed(CFG["seed"])
    for d in (CFG["model_dir"], CFG["log_dir"], CFG["plot_dir"]):
        Path(d).mkdir(parents=True, exist_ok=True)
    print("GPU:", tf.config.list_physical_devices("GPU"))

    labels, p_tr, y_tr = list_split("train")
    _, p_va, y_va = list_split("val", labels)
    _, p_te, y_te = list_split("test", labels)
    n = len(labels)
    print(f"✅ {n} classes | train {len(p_tr):,} | val {len(p_va):,} | test {len(p_te):,}")
    Path(CFG["model_dir"], "class_labels.json").write_text(json.dumps(labels, indent=2))

    train_ds = make_ds(p_tr, y_tr, n, True)
    val_ds   = make_ds(p_va, y_va, n, False)
    test_ds  = make_ds(p_te, y_te, n, False)
    cw = class_weights(y_tr, n)

    md = Path(CFG["model_dir"])
    resume = os.getenv("LEAFDOC_RESUME") == "1"
    h1 = h2 = None
    if resume and (md / "v2_last_phase2.keras").exists():
        print("↩️  Resuming phase 2"); model = tf.keras.models.load_model(md / "v2_last_phase2.keras")
        base = next(l for l in model.layers if isinstance(l, tf.keras.Model))
    else:
        if resume and (md / "v2_best_phase1.keras").exists():
            print("↩️  Phase 1 already done – loading it"); model = tf.keras.models.load_model(md / "v2_best_phase1.keras")
            base = next(l for l in model.layers if isinstance(l, tf.keras.Model))
        else:
            model, base = build_model(n)
            compile_model(model, CFG["lr_p1"])
            print("\n=== PHASE 1: frozen base ===")
            h1 = model.fit(train_ds, validation_data=val_ds, epochs=CFG["epochs_p1"],
                           class_weight=cw, callbacks=callbacks(1), verbose=1)
        base.trainable = True
        for layer in base.layers[:CFG["unfreeze_at"]]:
            layer.trainable = False
        compile_model(model, CFG["lr_p2"])
    print("\n=== PHASE 2: fine-tuning ===")
    h2 = model.fit(train_ds, validation_data=val_ds, epochs=CFG["epochs_p2"],
                   class_weight=cw, callbacks=callbacks(2), verbose=1)

    acc, new_acc, y_pred, probs = evaluate(model, test_ds, y_te, labels)
    plot_history([h1, h2])
    report = json.loads(Path(CFG["log_dir"], "v2_classification_report.json").read_text())
    plot_per_class(report, labels)

    model.save(md / "leafdoc_model_v2.keras")
    meta = {"architecture": "MobileNetV2", "version": 2, "num_classes": n, "input_size": CFG["img_size"],
            "class_labels": labels, "test_accuracy": acc, "test_accuracy_new_classes": new_acc,
            "train_images": int(len(p_tr)), "val_images": int(len(p_va)), "test_images": int(len(p_te)),
            "epochs": {"phase1": len(h1.history["loss"]) if h1 else None, "phase2": len(h2.history["loss"])},
            "saved_at": datetime.now().isoformat(), "tf_version": tf.__version__}
    (md / "metadata_v2.json").write_text(json.dumps(meta, indent=2))
    print(f"\n✅ Saved models/leafdoc_model_v2.keras | {(time.time()-t0)/60:.1f} min | test acc {acc*100:.2f}%")


if __name__ == "__main__":
    main()
