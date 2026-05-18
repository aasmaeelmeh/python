import tensorflow as tf
import os
import sys
from pathlib import Path 
sys.path.append(str(Path(__file__).resolve().parent.parent))

model_path = "ml/model/sign_model.h5"
tflite_path = "assets/tflite_model/sign_model.tflite"

os.makedirs("assets/tflite_model", exist_ok=True)

model = tf.keras.models.load_model(model_path)
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]  # reduce size
tflite_model = converter.convert()

with open(tflite_path, "wb") as f:
    f.write(tflite_model)

print(f" Model converted to TFLite and saved at {tflite_path}")