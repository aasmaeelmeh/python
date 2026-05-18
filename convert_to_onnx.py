from __future__ import annotations
from pathlib import Path
import shutil
import traceback
import numpy as np
import tensorflow as tf
import tf2onnx
import onnxruntime as ort

BASE_DIR = Path(__file__).resolve().parent

MODEL_H5_PATH = BASE_DIR / "model_lstm.h5"
SAVED_MODEL_DIR = BASE_DIR / "temp_saved_model"
MODEL_ONNX_PATH = BASE_DIR / "model_lstm.onnx"

SEQUENCE_LENGTH = 20
FEATURES = 84

def load_keras_model() -> tf.keras.Model:
    if not MODEL_H5_PATH.exists():
        raise FileNotFoundError(f"Missing Keras model file: {MODEL_H5_PATH}")
    return tf.keras.models.load_model(MODEL_H5_PATH)

def export_saved_model(model: tf.keras.Model) -> None:
    if SAVED_MODEL_DIR.exists():
        shutil.rmtree(SAVED_MODEL_DIR, ignore_errors=True)
    model.save(str(SAVED_MODEL_DIR), save_format="tf")

def convert_saved_model_to_onnx() -> None:
    if MODEL_ONNX_PATH.exists():
        try:
            MODEL_ONNX_PATH.unlink()
        except Exception:
            pass

    onnx_model, _ = tf2onnx.convert.from_saved_model(
        saved_model=str(SAVED_MODEL_DIR),
        opset=17,
        output_path=str(MODEL_ONNX_PATH),
    )

    if onnx_model is None:
        raise RuntimeError("ONNX conversion failed: no model was returned")

def verify_onnx_runtime() -> None:
    if not MODEL_ONNX_PATH.exists():
        raise FileNotFoundError(f"Missing ONNX model file: {MODEL_ONNX_PATH}")

    session = ort.InferenceSession(
        str(MODEL_ONNX_PATH),
        providers=["CPUExecutionProvider"],
    )

    input_name = session.get_inputs()[0].name
    dummy_input = np.random.rand(1, SEQUENCE_LENGTH, FEATURES).astype(np.float32)
    outputs = session.run(None, {input_name: dummy_input})

    if outputs is None or len(outputs) == 0:
        raise RuntimeError("ONNX Runtime verification failed: no outputs returned")

    print(f"[OK] ONNX exported to: {MODEL_ONNX_PATH}")
    print(f"[OK] CPU inference verification passed. Output shape: {np.asarray(outputs[0]).shape}")

def cleanup_temp_saved_model() -> None:
    if SAVED_MODEL_DIR.exists():
        shutil.rmtree(SAVED_MODEL_DIR, ignore_errors=True)

def main() -> None:
    try:
        model = load_keras_model()
        export_saved_model(model)
        convert_saved_model_to_onnx()
        verify_onnx_runtime()
    except Exception as exc:
        print("[ERROR] ONNX conversion failed")
        print(str(exc))
        print(traceback.format_exc())
        raise
    finally:
        cleanup_temp_saved_model()

if __name__ == "__main__":
    main()