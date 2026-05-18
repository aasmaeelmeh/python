from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Config:
    PROJECT_DIR = BASE_DIR
    ML_DIR = BASE_DIR / "ml"

    SEQUENCE_LENGTH = 20
    FEATURES = 84

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    INTERNAL_API_SECRET = os.getenv("INTERNAL_API_SECRET", "")
    TRANSLATION_API_URL = os.getenv("TRANSLATION_API_URL", "http://127.0.0.1:8000/api/history/")
    ONNX_MODEL_PATH = Path(os.getenv("ONNX_MODEL_PATH", str(ML_DIR / "model_lstm.onnx")))
    LABELS_PATH = Path(os.getenv("LABELS_PATH", str(ML_DIR / "labels.npy")))

    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
    MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.75"))
    FRAME_WIDTH = int(os.getenv("FRAME_WIDTH", "960"))
    FRAME_HEIGHT = int(os.getenv("FRAME_HEIGHT", "720"))

    @classmethod
    def validate(cls):
        errors = []
        if not cls.ONNX_MODEL_PATH.exists():
            errors.append(f"ONNX model not found: {cls.ONNX_MODEL_PATH}")
        if not cls.LABELS_PATH.exists():
            errors.append(f"Labels file not found: {cls.LABELS_PATH}")
        return errors