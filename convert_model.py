import os
from pathlib import path
import tensorflow as tf
import tf2onnx
import onnxruntime as ort
import numpy as np

def convert_to_onnx():
    h5_path = "ml/model_lstm.h5"
    onnx_path = "ml/model_lstm.onnx"
    
    if not os.path.exists(h5_path):
        print(f"❌ {h5_path} غير موجود!")
        print("شغّل train_lstm.py أولاً")
        return False
    
    print("🔄 Loading Keras model...")
    model = tf.keras.models.load_model(h5_path)
    
    input_signature = [tf.TensorSpec((None, 20, 84), tf.float32, name="input")]
    
    print("🔄 Converting to ONNX...")
    spec = (tf.TensorSpec((1, 20, 84), tf.float32, name="input"),)
    model_proto, _ = tf2onnx.convert.from_keras(model, input_signature=spec, opset=13)
    
    os.makedirs("ml", exist_ok=True)
    with open(onnx_path, "wb") as f:
        f.write(model_proto.SerializeToString())
    
    # 🔥 Test
    print("🧪 Testing ONNX...")
    session = ort.InferenceSession(onnx_path)
    dummy_input = np.random.randn(1, 20, 84).astype(np.float32)
    output = session.run(None, {"input": dummy_input})
    print(f"✅ ONNX OK - Output shape: {output[0].shape}")
    
    print(f"🎉 Converted: {h5_path} → {onnx_path}")
    return True

if __name__ == "__main__":
    convert_to_onnx()