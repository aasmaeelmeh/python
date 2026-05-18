from __future__ import annotations
import json
import pickle
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
import cv2
import mediapipe as mp
import numpy as np
from sklearn.preprocessing import LabelEncoder
from voxsign.utils.landmarks import (FEATURES,SEQUENCE_LENGTH,draw_hand_skeleton,extract_hand_landmarks,hands_detected,normalize_landmarks_improved)

ROOT = Path(__file__).resolve().parent.parent
ML_DIR = ROOT / "ml"
ML_DIR.mkdir(exist_ok=True)

DATA_FILE = ML_DIR / "sequence_data.npy"
LABELS_FILE = ML_DIR / "labels.npy"
ENCODER_FILE = ML_DIR / "label_encoder.pkl"
ENCODED_FILE = ML_DIR / "labels_encoded.npy"
JSON_LABELS_FILE = ML_DIR / "labels.json"

mp_hands = mp.solutions.hands


def _load(path: Path):
    if not path.exists() or path.stat().st_size == 0:
        return []
    return np.load(path, allow_pickle=True).tolist()


def _save(path: Path, data):
    np.save(path, np.array(data, dtype=object))


def _save_labels(labels):
    enc = LabelEncoder()
    encoded = enc.fit_transform(labels)

    with open(ENCODER_FILE, "wb") as f:
        pickle.dump(enc, f)

    np.save(ENCODED_FILE, encoded)
    JSON_LABELS_FILE.write_text(
        json.dumps(list(enc.classes_), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _key_to_label(key: int):
    if ord("0") <= key <= ord("9"):
        return chr(key)
    if ord("A") <= key <= ord("Z"):
        return chr(key).lower()
    return None


def _draw_hud(frame, label, total, detecting, recording, progress=0.0, ready=False):
    overlay = frame.copy()
    h, w = frame.shape[:2]

    cv2.rectangle(overlay, (15, 15), (430, 155), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)

    cv2.putText(frame, f"Label: {label or 'NONE'}", (30, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(frame, f"Samples: {total}", (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (220, 220, 220), 2, cv2.LINE_AA)

    status_color = (0, 255, 0) if detecting else (0, 0, 255)
    status_text = "HAND DETECTED" if detecting else "NO HAND"
    cv2.circle(frame, (370, 45), 14, status_color, -1)
    cv2.putText(frame, status_text, (395, 52),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, status_color, 2, cv2.LINE_AA)

    if ready:
        cv2.putText(frame, "READY", (30, 125),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2, cv2.LINE_AA)
    elif recording:
        cv2.putText(frame, "RECORDING", (30, 125),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 200, 255), 2, cv2.LINE_AA)

    if recording:
        bar_x, bar_y, bar_w, bar_h = 30, h - 45, w - 60, 18
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (50, 50, 50), 2)
        fill_w = int(bar_w * max(0.0, min(1.0, progress)))
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), (0, 255, 0), -1)

    return frame


def main():
    data = _load(DATA_FILE)
    labels = _load(LABELS_FILE)

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)

    if not cap.isOpened():
        raise RuntimeError("Cannot open camera")

    hands = mp_hands.Hands(
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    current_label = ""
    recording = False
    ready_counter = 0
    recorded_frames = 0
    sequence = []

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            hand_list = extract_hand_landmarks(results)
            detecting = hands_detected(results)

            for hand in hand_list:
                draw_hand_skeleton(frame, hand)

            ready = False
            if detecting:
                ready_counter += 1
                ready = ready_counter >= 5
            else:
                ready_counter = 0

            key = cv2.waitKey(1) & 0xFF
            picked = _key_to_label(key)
            if picked is not None:
                current_label = picked
                continue

            if key in (ord("q"), ord("Q")):
                break

            if key in (ord("z"), ord("Z")) and data:
                data.pop()
                labels.pop()
                continue

            if key in (ord("s"), ord("S")) and current_label and ready and not recording:
                recording = True
                recorded_frames = 0
                sequence = []

            if recording:
                features = normalize_landmarks_improved(hand_list, frame.shape)
                if len(features) != FEATURES:
                    features = (features + [0.0] * FEATURES)[:FEATURES]

                sequence.append(features)
                recorded_frames += 1

                progress = recorded_frames / SEQUENCE_LENGTH
                if recorded_frames >= SEQUENCE_LENGTH:
                    seq_arr = np.asarray(sequence[:SEQUENCE_LENGTH], dtype=np.float32)
                    if seq_arr.shape == (SEQUENCE_LENGTH, FEATURES):
                        data.append(seq_arr.tolist())
                        labels.append(current_label)

                    recording = False
                    sequence = []
                    recorded_frames = 0

                frame = _draw_hud(frame, current_label, len(data), detecting, recording, progress, ready)
            else:
                frame = _draw_hud(frame, current_label, len(data), detecting, recording, 0.0, ready)

            cv2.imshow("VoxSign Collector", frame)

    finally:
        cap.release()
        hands.close()
        cv2.destroyAllWindows()

    if data:
        _save(DATA_FILE, data)
        _save(LABELS_FILE, labels)
        _save_labels(labels)


if __name__ == "__main__":
    main()