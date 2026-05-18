from flask import Flask, request, jsonify
import subprocess
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
import os

app = Flask(__name__)
MODEL_PATH = "gemma-2b.gguf"  # نزّل من HuggingFace

@app.route("/generate", methods=["POST"])
def generate():
    prompt = request.json.get("text")
    cmd = [
        "./main", "-m", MODEL_PATH,
        "-p", f"Respond in Darija: {prompt}",
        "-n", "100", "--color"
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd="./llama.cpp")
        return jsonify({"response": result.stdout.strip()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5000)