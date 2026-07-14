"""
model.py
IEEE EcoLink — BIEC Perception Tier: MobileNetV2 Inference Engine.

Returns Prediction(category, confidence) where:
  - category   : one of ["Organic", "Plastic", "Other"]
  - confidence : C in the BIEC formula  I_u = (w * r_t) * (C * alpha)

Falls back to untrained model if waste_classifier.h5 / .keras not found.
"""

from __future__ import annotations

import io
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np
import tensorflow as tf
from PIL import Image


# Three BIEC categories (order MUST match training class_indices)
CLASSES = ["Organic", "Plastic", "Other"]
MODEL_DIR = Path("models")
MODEL_H5_PATH = MODEL_DIR / "waste_classifier.h5"
MODEL_KERAS_PATH = MODEL_DIR / "waste_classifier.keras"
IMG_SIZE = (224, 224)


def _resolve_model_path() -> Optional[Path]:
    """Return path to best available saved model, or None."""
    if MODEL_H5_PATH.exists():
        return MODEL_H5_PATH
    if MODEL_KERAS_PATH.exists():
        return MODEL_KERAS_PATH
    return None


def _build_untrained_model() -> tf.keras.Model:
    """Build untrained MobileNetV2 backbone — keeps prediction pipeline intact."""
    base = tf.keras.applications.MobileNetV2(
        input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False
    inputs = tf.keras.Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3))
    x = tf.keras.applications.mobilenet_v2.preprocess_input(inputs)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.2)(x)
    outputs = tf.keras.layers.Dense(len(CLASSES), activation="softmax")(x)
    return tf.keras.Model(inputs, outputs)


@dataclass
class Prediction:
    """
    BIEC Perception output.

    Attributes
    ----------
    category   : Waste label  ("Organic" | "Plastic" | "Other")
    confidence : Classifier Confidence Score C ∈ [0, 1]
    all_probs  : Full softmax probability vector (for logging/explainability)
    """
    category: str
    confidence: float
    all_probs: dict


class WasteClassifier:
    def __init__(self) -> None:
        os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
        model_path = _resolve_model_path()
        if model_path:
            print(f"[EcoLink] Attempting to load trained model from: {model_path}")
            try:
                self.model: tf.keras.Model = tf.keras.models.load_model(model_path, compile=False)
                self.is_trained = True
                print("[EcoLink] Model loaded successfully.")
            except Exception as e:
                print(f"[EcoLink] Failed to load model ({e}). Using untrained backbone fallback.")
                self.model = _build_untrained_model()
                self.is_trained = False
        else:
            print("[EcoLink] No trained model found — using untrained backbone (fallback).")
            print("          Run train.py to improve accuracy.")
            self.model = _build_untrained_model()
            self.is_trained = False

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _preprocess(self, img: Image.Image) -> np.ndarray:
        """PIL Image -> (1, 224, 224, 3) float32 array."""
        img = img.convert("RGB").resize(IMG_SIZE, Image.LANCZOS)
        arr = np.asarray(img, dtype=np.float32)
        return np.expand_dims(arr, axis=0)

    def _postprocess(self, probs: np.ndarray) -> Prediction:
        idx = int(np.argmax(probs))
        return Prediction(
            category=CLASSES[idx],
            confidence=float(probs[idx]),
            all_probs={CLASSES[i]: float(probs[i]) for i in range(len(CLASSES))}
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def predict_image_bytes(self, image_bytes: bytes) -> Prediction:
        """Predict from raw image bytes (upload or webcam capture)."""
        img = Image.open(io.BytesIO(image_bytes))
        arr = self._preprocess(img)
        probs = self.model.predict(arr, verbose=0)[0]
        return self._postprocess(probs)

    def predict_pil(self, img: Image.Image) -> Prediction:
        """Predict directly from a PIL Image."""
        arr = self._preprocess(img)
        probs = self.model.predict(arr, verbose=0)[0]
        return self._postprocess(probs)


# -------------------------------------------------------------------------
# Singleton access
# -------------------------------------------------------------------------
_CLASSIFIER: Optional[WasteClassifier] = None


def get_classifier() -> WasteClassifier:
    global _CLASSIFIER
    if _CLASSIFIER is None:
        _CLASSIFIER = WasteClassifier()
    return _CLASSIFIER
