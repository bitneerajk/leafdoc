"""
LeafDoc – Leaf presence check

The disease model was trained only on leaf photos, and its softmax output
always adds up to 100 %, so it "diagnoses" anything it is given (a bedsheet,
a pencil box, a face). This check runs before the model and rejects photos
that contain no plant leaf.

It is a colour test that needs no extra model, so it adds no memory and only a
few milliseconds on free hosting. It looks for the colours of leaf tissue:

  * green   (hue 25–95 on OpenCV's 0–179 scale): healthy leaf tissue
  * yellow  (hue 15–25): chlorosis, Haunglongbing, viral yellowing
  * brown   (hue 5–15): lesions, blight, scorch

A photo passes when at least LEAF_MIN_GREEN of it is green, or when there is
some green plus enough yellow/brown leaf tissue (badly diseased leaves).
Brown alone never passes, because wood, skin and soil are brown too.
"""

from __future__ import annotations

import io
from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image

# Defaults; app.config can override them.
LEAF_MIN_GREEN        = 0.08   # enough green on its own
LEAF_MIN_GREEN_SOME   = 0.03   # a little green ...
LEAF_MIN_PLANT_TOTAL  = 0.20   # ... plus this much green + yellow + brown

NO_LEAF_MESSAGE = (
    "No plant leaf was found in this photo. Please upload a clear, close-up "
    "photo of a single leaf (it should fill most of the frame) and try again."
)


@dataclass
class LeafCheckResult:
    is_leaf: bool
    green:   float
    yellow:  float
    brown:   float

    @property
    def plant_total(self) -> float:
        return self.green + self.yellow + self.brown

    def as_dict(self) -> dict:
        return {
            "is_leaf": self.is_leaf,
            "green":   round(self.green, 3),
            "yellow":  round(self.yellow, 3),
            "brown":   round(self.brown, 3),
        }


def _decode(image_bytes: bytes) -> np.ndarray:
    """Decode to a BGR array, falling back to Pillow for formats OpenCV lacks."""
    img = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        pil = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    return img


def check_leaf(
    image_bytes: bytes,
    min_green: float = LEAF_MIN_GREEN,
    min_green_some: float = LEAF_MIN_GREEN_SOME,
    min_plant_total: float = LEAF_MIN_PLANT_TOTAL,
) -> LeafCheckResult:
    img = _decode(image_bytes)
    h, w = img.shape[:2]
    scale = 256 / max(h, w)                     # small copy: fast and noise-tolerant
    if scale < 1:
        img = cv2.resize(img, (max(1, int(w * scale)), max(1, int(h * scale))),
                         interpolation=cv2.INTER_AREA)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hue, sat, val = cv2.split(hsv)

    green  = ((hue >= 25) & (hue <= 95) & (sat >= 40) & (val >= 30)).mean()
    yellow = ((hue >= 15) & (hue <  25) & (sat >= 60) & (val >= 50)).mean()
    brown  = ((hue >= 5)  & (hue <  15) & (sat >= 70) & (val >= 30)).mean()

    is_leaf = bool(
        green >= min_green
        or (green >= min_green_some and green + yellow + brown >= min_plant_total)
    )
    return LeafCheckResult(is_leaf, float(green), float(yellow), float(brown))
