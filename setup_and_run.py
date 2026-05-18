import os
from pathlib import  path
import subprocess
import sys

def install_requirements():
    print("📦 Installing requirements...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def check_files():
    required = ["ml/model_lstm.h5", "ml/label_encoder.pkl"]
    missing = [f for f in required if not os.path.exists(f)]
    if missing:
        print(f"❌ Missing: {missing}")
        print("شغّل: python collect_sequences.py → train_lstm.py")
        return False
    return True

def convert_model():
    if not os.path.exists("ml/model_lstm.onnx"):
        print("🔄 Converting to ONNX...")
        subprocess.check_call([sys.executable, "convert_model.py"])

def main():
    print("🚀 MoroSign AI Unlimited Edition")

    if not os.path.exists("ai/__init__.py"):
        print("❌ Folder structure غير صحيح")
        print("استعمل الهيكل أعلاه")
        return
    
    install_requirements()
    
    if check_files():
        convert_model()
        print("🎬 Starting app...")
        subprocess.check_call([sys.executable, "main.py"])
    else:
        print("❌ Fix files first!")

if __name__ == "__main__":
    main()