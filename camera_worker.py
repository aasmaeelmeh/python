from __future__ import annotations
import threading
import time
from collections import deque
from pathlib import Path
import cv2
import mediapipe as mp
import numpy as np
import onnxruntime as ort
from PyQt6.QtCore import QObject, pyqtSignal
from voxsign.config import Config
from voxsign.utils.landmarks import (
    FEATURES,
    SEQUENCE_LENGTH,
    draw_hand_skeleton,
    extract_hand_landmarks,
    hands_detected,
    normalize_landmarks_improved,
)

mp_hands = mp.solutions.hands

class CameraWorker(QObject, threading.Thread):
    frame_ready = pyqtSignal(np.ndarray)
    prediction_ready = pyqtSignal(str, float)
    confidence_ready = pyqtSignal(float)
    status_ready = pyqtSignal(str)

    def __init__(self, core=None):
        QObject.__init__(self)
        threading.Thread.__init__(self, daemon=True)
        self.core = core
        self.stop_event = threading.Event()
        self.sequence = deque(maxlen=SEQUENCE_LENGTH)
        self.prediction_history = deque(maxlen=5)
        self.feature_smoothing = [deque(maxlen=5) for _ in range(FEATURES)]
        self.onnx_session = None
        self.labels = []
        self.hands = None
        self._last_pred = "Nothing"
        self._last_conf = 0.0
        self.load_model()

    def load_model(self):
        model_path = Path(Config.ONNX_MODEL_PATH)
        if model_path.exists():
            self.onnx_session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
        labels_path = Path(Config.LABELS_PATH)
        if labels_path.exists():
            loaded = np.load(labels_path, allow_pickle=True)
            self.labels = [str(x) for x in loaded.tolist()]

    def _smooth_features(self, features):
        features = (list(features) + [0.0] * FEATURES)[:FEATURES]
        smoothed = []
        for i, value in enumerate(features):
            self.feature_smoothing[i].append(float(value))
            smoothed.append(float(np.mean(self.feature_smoothing[i])))
        return smoothed[:FEATURES]

    def _smooth_prediction(self, pred: str, conf: float):
        self.prediction_history.append((pred, conf))
        counts = {}
        conf_sum = {}
        for p, c in self.prediction_history:
            counts[p] = counts.get(p, 0) + 1
            conf_sum[p] = conf_sum.get(p, 0.0) + float(c)
        best_pred = max(counts.keys(), key=lambda p: (counts[p], conf_sum[p]))
        avg_conf = conf_sum[best_pred] / counts[best_pred]
        return best_pred, float(avg_conf)

    def _predict(self, seq_array: np.ndarray):
        if self.onnx_session is None:
            return "Nothing", 0.0
        input_name = self.onnx_session.get_inputs()[0].name
        outputs = self.onnx_session.run(None, {input_name: seq_array.astype(np.float32)})
        proba = outputs[0][0]
        idx = int(np.argmax(proba))
        conf = float(np.max(proba))
        pred = self.labels[idx] if idx < len(self.labels) else f"class_{idx}"
        return pred, conf

    def run(self):
        cap = None
        try:
            cap = cv2.VideoCapture(Config.CAMERA_INDEX)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.FRAME_WIDTH)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.FRAME_HEIGHT)

            if not cap.isOpened():
                self.status_ready.emit("Camera failed to open")
                return

            self.hands = mp_hands.Hands(
                max_num_hands=2,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.7,
            )

            self.status_ready.emit("Camera worker started")

            while not self.stop_event.is_set():
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.01)
                    continue

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = self.hands.process(rgb)

                hand_list = extract_hand_landmarks(results)
                detecting = hands_detected(results)

                for hand in hand_list:
                    draw_hand_skeleton(frame, hand)

                pred, conf = self._last_pred, self._last_conf

                if detecting:
                    features = normalize_landmarks_improved(hand_list, frame.shape)
                    features = self._smooth_features(features)
                    self.sequence.append(features)

                    if len(self.sequence) == SEQUENCE_LENGTH:
                        seq_array = np.asarray(self.sequence, dtype=np.float32)
                        if seq_array.shape == (SEQUENCE_LENGTH, FEATURES):
                            batch = seq_array.reshape(1, SEQUENCE_LENGTH, FEATURES).astype(np.float32)
                            pred, conf = self._predict(batch)
                            pred, conf = self._smooth_prediction(pred, conf)
                            self._last_pred = pred
                            self._last_conf = conf

                if self.core:
                    self.core.update_frame(frame, pred, conf)

                self.frame_ready.emit(frame)
                self.prediction_ready.emit(pred, conf)
                self.confidence_ready.emit(conf)
                time.sleep(0.033)

        except Exception as e:
            self.status_ready.emit(f"Worker error: {e}")
        finally:
            try:
                if cap is not None:
                    cap.release()
            except Exception:
                pass
            try:
                if self.hands is not None:
                    self.hands.close()
            except Exception:
                pass
            self.status_ready.emit("Camera worker stopped")

    def stop(self):
        self.stop_event.set()