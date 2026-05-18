from __future__ import annotations
from pathlib import Path
import json
import pickle
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent

SEQUENCE_DATA_PATH = BASE_DIR / "sequence_data.npy"
LABELS_PATH = BASE_DIR / "labels.npy"
LABELS_ENCODED_PATH = BASE_DIR / "labels_encoded.npy"
LABEL_ENCODER_PATH = BASE_DIR / "label_encoder.pkl"
LABELS_JSON_PATH = BASE_DIR / "labels.json"
X_TRAIN_PATH = BASE_DIR / "X_train.npy"
X_VAL_PATH = BASE_DIR / "X_val.npy"
Y_TRAIN_PATH = BASE_DIR / "y_train.npy"
Y_VAL_PATH = BASE_DIR / "y_val.npy"

SEQUENCE_LENGTH = 20
FEATURES = 84
TEST_SIZE = 0.15
RANDOM_STATE = 42

def load_sequence_data() -> np.ndarray:
    if not SEQUENCE_DATA_PATH.exists():
        raise FileNotFoundError(f"Missing input file: {SEQUENCE_DATA_PATH}")
    data = np.load(SEQUENCE_DATA_PATH, allow_pickle=True)
    if data.ndim != 3:
        raise ValueError(f"Expected 3D array of shape (samples, {SEQUENCE_LENGTH}, {FEATURES}), got {data.shape}")
    return data.astype(np.float32)

def load_labels_if_present() -> np.ndarray | None:
    if LABELS_PATH.exists():
        labels = np.load(LABELS_PATH, allow_pickle=True)
        return labels
    return None

def save_split_arrays(X_train: np.ndarray, X_val: np.ndarray, y_train: np.ndarray, y_val: np.ndarray) -> None:
    np.save(X_TRAIN_PATH, X_train)
    np.save(X_VAL_PATH, X_val)
    np.save(Y_TRAIN_PATH, y_train)
    np.save(Y_VAL_PATH, y_val)

def save_labels_artifacts(encoded_labels: np.ndarray, encoder: LabelEncoder) -> None:
    np.save(LABELS_ENCODED_PATH, encoded_labels)
    np.save(LABELS_PATH, np.array(encoder.classes_, dtype=object))
    with open(LABEL_ENCODER_PATH, "wb") as f:
        pickle.dump(encoder, f)

def save_labels_json(encoder: LabelEncoder, y_encoded: np.ndarray) -> None:
    payload = {
        "classes": [str(cls) for cls in encoder.classes_.tolist()],
        "y": y_encoded.tolist(),
        "sequence_length": SEQUENCE_LENGTH,
        "features": FEATURES,
        "num_samples": int(len(y_encoded)),
    }
    with open(LABELS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

def main() -> None:
    X = load_sequence_data()

    labels = load_labels_if_present()
    if labels is None:
        raise FileNotFoundError(
            f"Missing labels file: {LABELS_PATH}. "
            "Create labels.npy before preprocessing."
        )

    labels = np.asarray(labels).astype(str)
    if len(labels) != len(X):
        raise ValueError(f"Mismatch: {len(X)} sequences but {len(labels)} labels")

    if X.shape[1:] != (SEQUENCE_LENGTH, FEATURES):
        raise ValueError(f"Expected input shape (*, {SEQUENCE_LENGTH}, {FEATURES}), got {X.shape}")

    encoder = LabelEncoder()
    y_encoded = encoder.fit_transform(labels)

    X_train, X_val, y_train, y_val = train_test_split(
        X,
        y_encoded,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y_encoded if len(np.unique(y_encoded)) > 1 else None,
    )

    save_split_arrays(X_train, X_val, y_train, y_val)
    save_labels_artifacts(y_encoded, encoder)
    save_labels_json(encoder, y_encoded)

    print(f"[OK] Loaded sequences from: {SEQUENCE_DATA_PATH}")
    print(f"[OK] Loaded labels from: {LABELS_PATH}")
    print(f"[OK] Saved X_train to: {X_TRAIN_PATH}")
    print(f"[OK] Saved X_val to: {X_VAL_PATH}")
    print(f"[OK] Saved y_train to: {Y_TRAIN_PATH}")
    print(f"[OK] Saved y_val to: {Y_VAL_PATH}")
    print(f"[OK] Saved labels_encoded to: {LABELS_ENCODED_PATH}")
    print(f"[OK] Saved label_encoder to: {LABEL_ENCODER_PATH}")
    print(f"[OK] Saved labels.json to: {LABELS_JSON_PATH}")

if __name__ == "__main__":
    main()