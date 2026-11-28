"""
LeafDoc – Convert the trained Keras model to TensorFlow Lite (for free 512 MB hosting)

    python convert_tflite.py --model models/leafdoc_model.h5 --out models/leafdoc_model.tflite

It (1) converts with dynamic-range quantisation (weights int8, ~4x smaller, float in/out),
(2) checks the TFLite output against the Keras output on random inputs,
(3) copies class_labels.json next to the output so the API uses the right label order.
"""
import argparse, json, shutil
from pathlib import Path
import numpy as np
import tensorflow as tf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="models/leafdoc_model.h5")
    ap.add_argument("--out",   default="models/leafdoc_model.tflite")
    ap.add_argument("--no-quant", action="store_true", help="keep float32 weights (bigger, exact)")
    ap.add_argument("--eval-dir", default="data/PlantVillage/test",
                    help="test folder to compare Keras vs TFLite accuracy (skipped if missing)")
    ap.add_argument("--per-class", type=int, default=15, help="images per class used for that comparison")
    a = ap.parse_args()

    model = tf.keras.models.load_model(a.model)
    conv = tf.lite.TFLiteConverter.from_keras_model(model)
    if not a.no_quant:
        conv.optimizations = [tf.lite.Optimize.DEFAULT]
    blob = conv.convert()
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(blob)
    print(f"✅ Saved {out}  ({len(blob)/1e6:.1f} MB)")

    # verify
    interp = tf.lite.Interpreter(model_path=str(out)); interp.allocate_tensors()
    i, o = interp.get_input_details()[0]["index"], interp.get_output_details()[0]["index"]
    rng = np.random.default_rng(0); agree = 0; n = 20; worst = 0.0
    for _ in range(n):
        x = rng.random((1, *model.input_shape[1:]), dtype=np.float32)
        ref = model.predict(x, verbose=0)[0]
        interp.set_tensor(i, x); interp.invoke(); got = interp.get_tensor(o)[0]
        agree += int(np.argmax(ref) == np.argmax(got)); worst = max(worst, float(np.abs(ref - got).max()))
    print(f"✅ Top-1 agreement with Keras on {n} random inputs: {agree}/{n} (max prob diff {worst:.4f})")

    # compare real accuracy (quantisation can cost a little)
    ev = Path(a.eval_dir)
    if ev.is_dir():
        from PIL import Image
        size = model.input_shape[1]; ok_k = ok_t = n = 0
        for ci, cdir in enumerate(sorted(d for d in ev.iterdir() if d.is_dir())):
            for f in sorted(cdir.iterdir())[: a.per_class]:
                x = np.asarray(Image.open(f).convert("RGB").resize((size, size)), dtype=np.float32)[None] / 255.0
                ok_k += int(np.argmax(model.predict(x, verbose=0)[0]) == ci)
                interp.set_tensor(i, x); interp.invoke()
                ok_t += int(np.argmax(interp.get_tensor(o)[0]) == ci); n += 1
        print(f"✅ Accuracy on {n} test images  |  Keras: {ok_k/n*100:.2f}%   TFLite: {ok_t/n*100:.2f}%")
    else:
        print(f"ℹ️  {ev} not found - skipped the real-image accuracy comparison")

    src = Path(a.model).with_name("class_labels.json")
    dst = out.with_name("class_labels.json")
    if src.exists():
        if src.resolve() != dst.resolve():
            shutil.copy(src, dst)
        print("✅ class_labels.json is next to the .tflite file")
    else:
        print("⚠️  class_labels.json not found next to the model – the API will use its built-in label list")


if __name__ == "__main__":
    main()
