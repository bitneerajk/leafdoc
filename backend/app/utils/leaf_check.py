"""
LeafDoc – Leaf presence check

The disease model was trained only on leaf photos, and its softmax output
always adds up to 100 %, so it "diagnoses" anything it is given (a bedsheet,
a pencil box, a selfie). This check runs before the model and rejects photos
that contain no plant leaf.

It needs no extra model, so it adds no memory and only a few milliseconds on
free hosting. It measures, on a 256 px copy of the photo:

  * leaf colours   green (hue 25–95 on OpenCV's 0–179 scale), yellow (15–25)
                   for chlorosis, brown (5–15) for lesions
  * green quality  real leaves are a saturated green with visible veins and
                   texture; clothes, walls and toys are paler and smoother
  * skin           a large skin-coloured area means a person, not a leaf

Verdicts:
  "leaf"     clearly a leaf; diagnose normally
  "weak"     some leaf-like colour but not convincing; diagnose only if the
             model itself is confident (the router enforces this)
  "no_leaf"  reject before running the model
"""

from __future__ import annotations

import io
from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image

# Thresholds (fractions of the photo unless stated)
MIN_GREEN_WEAK     = 0.08   # least green for any chance of being a leaf
MIN_GREEN_SOME     = 0.03   # a little green ...
MIN_PLANT_TOTAL    = 0.20   # ... plus this much green + yellow + brown
MIN_GREEN_STRONG   = 0.15   # leaf-like green needed for a clear "leaf" verdict
MIN_GREEN_SAT      = 55     # median saturation (0-255) of the green area
MIN_GREEN_TEXTURE  = 8.0    # mean Laplacian magnitude inside the green area
MAX_SKIN           = 0.30   # more skin than this (with little green) = person
SKIN_GREEN_LIMIT   = 0.40   # ... unless the leaf clearly dominates

NO_LEAF_MESSAGE = (
    "No plant leaf was found in this photo. Please upload a clear, close-up "
    "photo of a single leaf (it should fill most of the frame) and try again."
)
PERSON_MESSAGE = (
    "This photo looks like a person, not a plant leaf. Please upload a clear, "
    "close-up photo of a single leaf and try again."
)
UNSURE_LEAF_MESSAGE = (
    "LeafDoc could not recognise a plant leaf in this photo. Please take a "
    "sharp, close-up photo of a single leaf in daylight, filling most of the "
    "frame, and try again."
)


@dataclass
class LeafCheckResult:
    verdict: str            # "leaf", "weak" or "no_leaf"
    reason:  str            # message for the user when verdict is not "leaf"
    green:   float
    yellow:  float
    brown:   float
    skin:    float
    green_saturation: float
    green_texture:    float

    @property
    def is_leaf(self) -> bool:
        """True unless the photo is rejected outright."""
        return self.verdict != "no_leaf"

    def as_dict(self) -> dict:
        return {
            "verdict": self.verdict,
            "green":   round(self.green, 3),
            "yellow":  round(self.yellow, 3),
            "brown":   round(self.brown, 3),
            "skin":    round(self.skin, 3),
            "green_saturation": round(self.green_saturation, 1),
            "green_texture":    round(self.green_texture, 1),
        }


def _decode(image_bytes: bytes) -> np.ndarray:
    """Decode to a BGR array, falling back to Pillow for formats OpenCV lacks."""
    img = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        pil = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    return img


def check_leaf(image_bytes: bytes) -> LeafCheckResult:
    img = _decode(image_bytes)
    h, w = img.shape[:2]
    scale = 256 / max(h, w)                     # small copy: fast and noise-tolerant
    if scale < 1:
        img = cv2.resize(img, (max(1, int(w * scale)), max(1, int(h * scale))),
                         interpolation=cv2.INTER_AREA)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hue, sat, val = cv2.split(hsv)
    green_mask = (hue >= 25) & (hue <= 95) & (sat >= 40) & (val >= 30)
    green  = float(green_mask.mean())
    yellow = float(((hue >= 15) & (hue < 25) & (sat >= 60) & (val >= 50)).mean())
    brown  = float(((hue >= 5)  & (hue < 15) & (sat >= 70) & (val >= 30)).mean())

    _, cr, cb = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb))
    skin = float(((cr >= 135) & (cr <= 180) & (cb >= 85) & (cb <= 135) & (val >= 60)).mean())

    if green_mask.any():
        green_sat = float(np.median(sat[green_mask]))
        lap = np.abs(cv2.Laplacian(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.CV_32F))
        green_tex = float(lap[green_mask].mean())
    else:
        green_sat = green_tex = 0.0

    def result(verdict: str, reason: str = "") -> LeafCheckResult:
        return LeafCheckResult(verdict, reason, green, yellow, brown, skin, green_sat, green_tex)

    # Leaf-like green: saturated and textured (veins), unlike clothes or walls.
    leafy_green = green_sat >= MIN_GREEN_SAT and green_tex >= MIN_GREEN_TEXTURE

    # Brown/orange lesions also fall in the skin range, so only call it a
    # person when the green does not look like leaf tissue either.
    if skin >= MAX_SKIN and green < SKIN_GREEN_LIMIT and not leafy_green:
        return result("no_leaf", PERSON_MESSAGE)

    candidate = green >= MIN_GREEN_WEAK or (
        green >= MIN_GREEN_SOME and green + yellow + brown >= MIN_PLANT_TOTAL)
    if not candidate:
        return result("no_leaf", NO_LEAF_MESSAGE)

    strong = green >= MIN_GREEN_STRONG and leafy_green
    return result("leaf") if strong else result("weak", UNSURE_LEAF_MESSAGE)
