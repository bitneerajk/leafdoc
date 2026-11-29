"""
LeafDoc – MobileNetV2 Plant Disease Detection Training Script
Dataset : PlantVillage (54,306 images · 38 classes · 14 crops)
Run     : python train.py
"""

import os, json, time, warnings
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
warnings.filterwarnings("ignore")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, CSVLogger
from tensorflow.keras.optimizers import Adam
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

# ── Config ────────────────────────────────────────────────────────────────────
CFG = {
    "data_dir"   : "data/PlantVillage",
    "model_dir"  : "models",
    "log_dir"    : "logs",
    "plot_dir"   : "plots",
    "img_size"   : 224,
    "batch_size" : 32,
    "epochs_p1"  : int(os.getenv("LEAFDOC_EPOCHS_P1", 30)),
    "epochs_p2"  : int(os.getenv("LEAFDOC_EPOCHS_P2", 20)),
    "lr_p1"      : 1e-3,
    "lr_p2"      : 1e-5,
    "unfreeze_at": 100,
    "dropout"    : 0.3,
    "dense_units": 256,
    "num_classes": 38,
    "threshold"  : 0.70,
    "seed"       : 42,
}

CLASS_LABELS = [
    "Apple___Apple_scab","Apple___Black_rot","Apple___Cedar_apple_rust","Apple___healthy",
    "Blueberry___healthy","Cherry_(including_sour)___Powdery_mildew","Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot","Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight","Corn_(maize)___healthy",
    "Grape___Black_rot","Grape___Esca_(Black_Measles)","Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy","Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot","Peach___healthy","Pepper,_bell___Bacterial_spot","Pepper,_bell___healthy",
    "Potato___Early_blight","Potato___Late_blight","Potato___healthy",
    "Raspberry___healthy","Soybean___healthy","Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch","Strawberry___healthy",
    "Tomato___Bacterial_spot","Tomato___Early_blight","Tomato___Late_blight","Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot","Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot","Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus","Tomato___healthy",
]


def setup():
    tf.random.set_seed(CFG["seed"])
    np.random.seed(CFG["seed"])
    for d in [CFG["model_dir"], CFG["log_dir"], CFG["plot_dir"]]:
        Path(d).mkdir(parents=True, exist_ok=True)
    gpus = tf.config.list_physical_devices("GPU")
    if gpus:
        [tf.config.experimental.set_memory_growth(g, True) for g in gpus]
        print(f"✅ GPU: {len(gpus)} device(s)")
    else:
        print("⚠️  No GPU — training on CPU")
    print(f"✅ TensorFlow {tf.__version__}")


def build_generators():
    """Reads data/PlantVillage/{train,val,test}/<class>/*.jpg (made by
    prepare_dataset.py or prepare_dataset_tfds.py). Only the training set is
    augmented; the test set is never seen during training or tuning."""
    size = CFG["img_size"]
    root = Path(CFG["data_dir"])
    for sub in ("train", "val", "test"):
        if not (root / sub).is_dir():
            raise SystemExit(f"❌ {root / sub} not found. Run prepare_dataset first.")
    train_gen = ImageDataGenerator(
        rescale=1.0/255,
        horizontal_flip=True, rotation_range=30,
        zoom_range=0.2, width_shift_range=0.1,
        height_shift_range=0.1, shear_range=15,
        brightness_range=[0.8, 1.2], fill_mode="nearest",
    )
    plain_gen = ImageDataGenerator(rescale=1.0/255)

    train = train_gen.flow_from_directory(
        root / "train", target_size=(size, size),
        batch_size=CFG["batch_size"], class_mode="categorical", seed=CFG["seed"],
    )
    val = plain_gen.flow_from_directory(
        root / "val", target_size=(size, size),
        batch_size=CFG["batch_size"], class_mode="categorical", shuffle=False,
    )
    test = plain_gen.flow_from_directory(
        root / "test", target_size=(size, size),
        batch_size=CFG["batch_size"], class_mode="categorical", shuffle=False,
    )
    labels = [k for k, _ in sorted(train.class_indices.items(), key=lambda kv: kv[1])]
    assert len(labels) == CFG["num_classes"], f"expected {CFG['num_classes']} classes, found {len(labels)}"
    assert val.class_indices == train.class_indices == test.class_indices, "class folders differ between splits"
    CFG["labels"] = labels
    print(f"✅ Train: {train.samples:,} | Val: {val.samples:,} | Test: {test.samples:,} | Classes: {len(labels)}")
    with open(Path(CFG["model_dir"]) / "class_indices.json", "w") as f:
        json.dump(train.class_indices, f, indent=2)
    with open(Path(CFG["model_dir"]) / "class_labels.json", "w") as f:
        json.dump(labels, f, indent=2)
    return train, val, test


def build_model():
    size = CFG["img_size"]
    base = MobileNetV2(input_shape=(size, size, 3), include_top=False, weights="imagenet")
    base.trainable = False

    inputs = layers.Input(shape=(size, size, 3))
    x = base(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(CFG["dense_units"], activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(CFG["dropout"])(x)
    outputs = layers.Dense(CFG["num_classes"], activation="softmax")(x)

    model = Model(inputs, outputs, name="LeafDoc_MobileNetV2")
    print(f"✅ Total params: {model.count_params():,}")
    return model, base


def get_callbacks(phase):
    return [
        ModelCheckpoint(
            str(Path(CFG["model_dir"]) / f"best_phase{phase}.keras"),
            monitor="val_accuracy", save_best_only=True, verbose=1,
        ),
        EarlyStopping(monitor="val_accuracy", patience=7,
                      restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3,
                          min_lr=1e-7, verbose=1),
        CSVLogger(str(Path(CFG["log_dir"]) / f"phase{phase}.csv")),
    ]


def train_phase1(model, train, val):
    print("\n" + "="*55)
    print("  PHASE 1 — Feature Extraction (base frozen)")
    print("="*55)
    model.compile(optimizer=Adam(CFG["lr_p1"]),
                  loss="categorical_crossentropy",
                  metrics=["accuracy",
                           tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3")])
    hist = model.fit(train, epochs=CFG["epochs_p1"], validation_data=val,
                     callbacks=get_callbacks(1), verbose=1)
    print(f"✅ Phase 1 best val acc: {max(hist.history['val_accuracy']):.4f}")
    return model, hist


def train_phase2(model, base, train, val):
    print("\n" + "="*55)
    print(f"  PHASE 2 — Fine-tuning (unfreeze from layer {CFG['unfreeze_at']})")
    print("="*55)
    base.trainable = True
    for layer in base.layers[:CFG["unfreeze_at"]]:
        layer.trainable = False
    model.compile(optimizer=Adam(CFG["lr_p2"]),
                  loss="categorical_crossentropy",
                  metrics=["accuracy",
                           tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3")])
    hist = model.fit(train, epochs=CFG["epochs_p2"], validation_data=val,
                     callbacks=get_callbacks(2), verbose=1)
    print(f"✅ Phase 2 best val acc: {max(hist.history['val_accuracy']):.4f}")
    return model, hist


def evaluate(model, test):
    print("\n" + "="*55 + "\n  EVALUATION\n" + "="*55)
    test.reset()
    probs  = model.predict(test, verbose=1)
    y_pred = np.argmax(probs, axis=1)
    y_true = test.classes
    acc    = np.mean(y_pred == y_true)
    print(f"\n✅ Test Accuracy: {acc*100:.2f}%")
    print(classification_report(y_true, y_pred,
          target_names=CFG["labels"], digits=3))
    return y_true, y_pred, acc


def plot_history(h1, h2=None):
    if h1 is None:           # resumed run: only phase 2 history exists
        h1, h2 = h2, None
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("LeafDoc Training History", fontweight="bold")
    for ax, metric in zip(axes, ["accuracy", "loss"]):
        e1 = range(1, len(h1.history[metric]) + 1)
        ax.plot(e1, h1.history[metric],         "g-o", ms=3, label="Train P1")
        ax.plot(e1, h1.history[f"val_{metric}"],"g--s",ms=3, label="Val P1")
        if h2:
            offset = len(h1.history[metric])
            e2 = range(offset + 1, offset + len(h2.history[metric]) + 1)
            ax.plot(e2, h2.history[metric],          "b-o", ms=3, label="Train P2")
            ax.plot(e2, h2.history[f"val_{metric}"], "b--s",ms=3, label="Val P2")
            ax.axvline(offset + 0.5, color="orange", lw=1.5, ls="--", label="Phase 2 start")
        if metric == "accuracy":
            ax.axhline(0.90, color="red", lw=1.2, ls=":", label="90% target")
        ax.set_title(metric.capitalize(), fontweight="bold")
        ax.set_xlabel("Epoch")
        ax.legend(fontsize=9)
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(Path(CFG["plot_dir"]) / "training_history.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("✅ Plot saved → plots/training_history.png")


def plot_confusion_matrix(y_true, y_pred):
    cm     = confusion_matrix(y_true, y_pred)
    cm_norm = cm.astype("float") / cm.sum(axis=1, keepdims=True)
    labels = [l.split("___")[-1][:15] for l in CFG["labels"]]
    fig, ax = plt.subplots(figsize=(20, 18))
    sns.heatmap(cm_norm, annot=False, cmap="Greens", ax=ax,
                xticklabels=labels, yticklabels=labels, linewidths=0.3)
    ax.set_title("Normalized Confusion Matrix (38 Classes)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Predicted"); ax.set_ylabel("True")
    ax.tick_params(axis="x", rotation=90, labelsize=7)
    ax.tick_params(axis="y", rotation=0,  labelsize=7)
    plt.tight_layout()
    plt.savefig(Path(CFG["plot_dir"]) / "confusion_matrix.png", dpi=130, bbox_inches="tight")
    plt.close()
    print("✅ Confusion matrix saved → plots/confusion_matrix.png")


def save_model(model, acc):
    path = Path(CFG["model_dir"]) / "leafdoc_model.h5"
    model.save(str(path))
    meta = {
        "architecture": "MobileNetV2",
        "num_classes":  CFG["num_classes"],
        "input_size":   CFG["img_size"],
        "class_labels": CFG["labels"],
        "accuracy":     float(acc),
        "threshold":    CFG["threshold"],
        "saved_at":     datetime.now().isoformat(),
        "tf_version":   tf.__version__,
    }
    with open(Path(CFG["model_dir"]) / "metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"✅ Model saved → {path}")
    return str(path)


def main():
    t0 = time.time()
    print("\n🌿 LeafDoc Plant Disease Detection — Training\n" + "="*55)
    setup()
    train, val, test = build_generators()
    ckpt = Path(CFG["model_dir"]) / "best_phase1.keras"
    if os.getenv("LEAFDOC_RESUME_P2") == "1" and ckpt.exists():
        # Skip phase 1: continue from the best phase-1 checkpoint saved by an earlier run.
        print(f"↩️  Resuming from {ckpt} (phase 1 skipped)")
        model = tf.keras.models.load_model(ckpt)
        base  = next(l for l in model.layers if isinstance(l, tf.keras.Model))
        h1    = None
    else:
        model, base = build_model()
        model, h1   = train_phase1(model, train, val)
    model, h2   = train_phase2(model, base, train, val)
    y_true, y_pred, acc = evaluate(model, test)
    plot_history(h1, h2)
    plot_confusion_matrix(y_true, y_pred)
    save_model(model, acc)
    print(f"\n✅ Done in {(time.time()-t0)/60:.1f} min | Accuracy: {acc*100:.2f}%\n")


if __name__ == "__main__":
    main()
