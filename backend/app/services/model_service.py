import json, re, time, logging, threading
import numpy as np
from pathlib import Path
from typing import Optional
import cv2
from PIL import Image
import io

logger = logging.getLogger(__name__)

CLASS_LABELS = [
    "Apple___Apple_scab","Apple___Black_rot","Apple___Cedar_apple_rust","Apple___healthy",
    "Blueberry___healthy","Cherry_(including_sour)___Powdery_mildew","Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot","Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight","Corn_(maize)___healthy",
    "Grape___Black_rot","Grape___Esca_(Black_Measles)","Grape___Leaf_blight_(Isariopsis_Leaf_Spot)","Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)","Peach___Bacterial_spot","Peach___healthy",
    "Pepper,_bell___Bacterial_spot","Pepper,_bell___healthy",
    "Potato___Early_blight","Potato___Late_blight","Potato___healthy",
    "Raspberry___healthy","Soybean___healthy","Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch","Strawberry___healthy",
    "Tomato___Bacterial_spot","Tomato___Early_blight","Tomato___Late_blight",
    "Tomato___Leaf_Mold","Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite","Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus","Tomato___Tomato_mosaic_virus","Tomato___healthy",
]


NOT_A_PLANT_LABEL = "Other___Not_a_plant"   # v2 model: photos that are not plants


def _label_key(label: str) -> str:
    """'Corn_(maize)___Common_rust_' and 'Corn___Common_rust' -> 'corn___common_rust'."""
    return re.sub(r"_?\([^)]*\)", "", label).rstrip("_").lower()


_CANONICAL = {_label_key(l): l for l in CLASS_LABELS}


def canonical_label(label: str) -> str:
    """Map a training label to the PlantVillage name used in the diseases table.

    The training notebook shortened six names (e.g. 'Corn___healthy' for
    'Corn_(maize)___healthy'); without this they find no disease record."""
    return _CANONICAL.get(_label_key(label), label)


class ModelService:
    """Loads either a Keras (.h5/.keras) model or a TensorFlow Lite (.tflite) model.

    The TFLite path needs no TensorFlow, only the small `ai-edge-litert`
    (or `tflite-runtime`) package, so it fits on free 512 MB hosting.
    """

    def __init__(self, model_path: str, input_size: int = 224, threshold: float = 0.70):
        self.model_path   = model_path
        self.input_size   = input_size
        self.threshold    = threshold
        self.model        = None
        self.model_loaded = False
        self.is_tflite    = str(model_path).lower().endswith(".tflite")
        self.labels       = list(CLASS_LABELS)
        self._lock        = threading.Lock()   # TFLite interpreters are not thread-safe

    @property
    def has_reject_class(self) -> bool:
        """True for the v2 model, which has a 'not a plant' class."""
        return NOT_A_PLANT_LABEL in self.labels

    # -- helpers -----------------------------------------------------------
    def _load_labels(self):
        """Use class_labels.json next to the model (written by the training
        scripts) so label order always matches the trained model."""
        f = Path(self.model_path).with_name("class_labels.json")
        if f.exists():
            labels = json.loads(f.read_text())
            if isinstance(labels, dict):          # {"label": index} -> ordered list
                labels = [k for k, _ in sorted(labels.items(), key=lambda kv: kv[1])]
            self.labels = [canonical_label(l) for l in labels]
            logger.info(f"Loaded {len(labels)} class labels from {f.name}")

    @staticmethod
    def _tflite_interpreter_cls():
        try:
            from ai_edge_litert.interpreter import Interpreter
            return Interpreter
        except ImportError:
            pass
        try:
            from tflite_runtime.interpreter import Interpreter
            return Interpreter
        except ImportError:
            import tensorflow as tf
            return tf.lite.Interpreter

    def load_model(self):
        try:
            if not Path(self.model_path).exists():
                logger.warning(f"⚠️  Model not found at {self.model_path}")
                return False
            logger.info(f"🔄 Loading model from {self.model_path}...")
            self._load_labels()
            dummy = np.zeros((1, self.input_size, self.input_size, 3), dtype=np.float32)
            if self.is_tflite:
                self.model = self._tflite_interpreter_cls()(model_path=str(self.model_path))
                self.model.allocate_tensors()
                self._in  = self.model.get_input_details()[0]["index"]
                self._out = self.model.get_output_details()[0]["index"]
            else:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(self.model_path)
            self.model_loaded = True
            self._infer(dummy)                      # warm-up
            logger.info("✅ Model loaded and warmed up")
            return True
        except Exception as e:
            self.model_loaded = False
            logger.error(f"❌ Model load error: {e}")
            return False

    def _infer(self, batch: np.ndarray) -> np.ndarray:
        if self.is_tflite:
            with self._lock:
                self.model.set_tensor(self._in, batch)
                self.model.invoke()
                return self.model.get_tensor(self._out).copy()[0]
        return self.model.predict(batch, verbose=0)[0]

    def preprocess_image(self, image_bytes: bytes) -> np.ndarray:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img   = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        img = cv2.resize(img, (self.input_size, self.input_size))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = img.astype(np.float32) / 255.0
        return np.expand_dims(img, axis=0)

    def predict(self, image_bytes: bytes) -> dict:
        if not self.model_loaded:
            raise RuntimeError("Model not loaded")
        start = time.time()
        img   = self.preprocess_image(image_bytes)
        preds = self._infer(img)
        top_idx   = int(np.argmax(preds))
        top_conf  = float(preds[top_idx])
        top_label = self.labels[top_idx]
        top3 = [
            {"class_label": self.labels[int(i)], "confidence": round(float(preds[i]) * 100, 2)}
            for i in np.argsort(preds)[::-1][:3]
        ]
        parts = top_label.split("___")
        return {
            "class_label":     top_label,
            "crop":            parts[0].replace("_", " ") if len(parts) > 0 else "Unknown",
            "disease":         parts[1].replace("_", " ") if len(parts) > 1 else "Unknown",
            "is_healthy":      "healthy" in top_label.lower(),
            "confidence":      round(top_conf * 100, 2),
            "confidence_raw":  top_conf,
            "above_threshold": top_conf >= self.threshold,
            "top_predictions": top3,
            "processing_time": round(time.time() - start, 3),
        }


_model_service: Optional[ModelService] = None


def get_model_service() -> ModelService:
    global _model_service
    if _model_service is None:
        from app.config import settings
        _model_service = ModelService(
            model_path=settings.MODEL_PATH,
            input_size=settings.MODEL_INPUT_SIZE,
            threshold=settings.CONFIDENCE_THRESHOLD,
        )
        _model_service.load_model()
    return _model_service
