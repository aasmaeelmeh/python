from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import tensorflow as tf
from keras import layers, models, callbacks
from sklearn.metrics import classification_report, confusion_matrix

BASE_DIR = Path(__file__).resolve().parent

X_TRAIN_PATH = BASE_DIR / "X_train.npy"
X_VAL_PATH = BASE_DIR / "X_val.npy"
Y_TRAIN_PATH = BASE_DIR / "y_train.npy"
Y_VAL_PATH = BASE_DIR / "y_val.npy"
LABELS_JSON_PATH = BASE_DIR / "labels.json"
MODEL_H5_PATH = BASE_DIR / "model_lstm.h5"

SEQUENCE_LENGTH = 20
FEATURES = 84
BATCH_SIZE = 32
EPOCHS = 80
LEARNING_RATE = 1e-3

def load_training_data():
    for path in [X_TRAIN_PATH, X_VAL_PATH, Y_TRAIN_PATH, Y_VAL_PATH, LABELS_JSON_PATH]:
        if not path.exists():
            raise FileNotFoundError(f"Missing required file: {path}")

    X_train = np.load(X_TRAIN_PATH, allow_pickle=True).astype(np.float32)
    X_val = np.load(X_VAL_PATH, allow_pickle=True).astype(np.float32)
    y_train = np.load(Y_TRAIN_PATH, allow_pickle=True).astype(np.int64)
    y_val = np.load(Y_VAL_PATH, allow_pickle=True).astype(np.int64)

    with open(LABELS_JSON_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

    classes = meta.get("classes", [])
    if not classes:
        raise ValueError("labels.json does not contain a valid 'classes' list")

    if X_train.shape[1:] != (SEQUENCE_LENGTH, FEATURES):
        raise ValueError(f"X_train shape mismatch: expected (*, {SEQUENCE_LENGTH}, {FEATURES}), got {X_train.shape}")

    if X_val.shape[1:] != (SEQUENCE_LENGTH, FEATURES):
        raise ValueError(f"X_val shape mismatch: expected (*, {SEQUENCE_LENGTH}, {FEATURES}), got {X_val.shape}")

    return X_train, X_val, y_train, y_val, classes

def build_model(num_classes: int) -> tf.keras.Model:
    model = models.Sequential(
        [
            layers.Input(shape=(SEQUENCE_LENGTH, FEATURES)),
            layers.LSTM(128, return_sequences=True),
            layers.Dropout(0.3),
            layers.LSTM(64),
            layers.Dropout(0.3),
            layers.Dense(64, activation="relu"),
            layers.Dense(num_classes, activation="softmax"),
        ]
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model

def main() -> None:
    X_train, X_val, y_train, y_val, classes = load_training_data()

    num_classes = len(classes)
    if num_classes < 2:
        raise ValueError("Need at least 2 classes to train the classifier")

    model = build_model(num_classes)

    cbs = [
        callbacks.EarlyStopping(
            monitor="val_accuracy",
            patience=12,
            restore_best_weights=True,
        ),
        callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            patience=5,
            factor=0.5,
            min_lr=1e-6,
        ),
        callbacks.ModelCheckpoint(
            filepath=str(MODEL_H5_PATH),
            monitor="val_accuracy",
            save_best_only=True,
            save_weights_only=False,
        ),
    ]

    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_val, y_val),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        callbacks=cbs,
        verbose=1,
    )

    model.save(MODEL_H5_PATH)

    y_pred = np.argmax(model.predict(X_val, verbose=0), axis=1)
    print("\nClassification Report:")
    print(classification_report(y_val, y_pred, target_names=[str(c) for c in classes], zero_division=0))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_val, y_pred))

    print(f"\n[OK] Model saved to: {MODEL_H5_PATH}")
    print(f"[OK] Training data loaded from: {X_TRAIN_PATH}, {X_VAL_PATH}")
    print(f"[OK] Labels metadata loaded from: {LABELS_JSON_PATH}")

if __name__ == "__main__":
    main()