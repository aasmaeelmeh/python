from __future__ import annotations
import numpy as np
import mediapipe as mp

SEQUENCE_LENGTH = 20
FEATURES = 84
HALF_FEATURES = 42

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

def draw_hand_skeleton(frame, hand_landmarks):
    if frame is None or hand_landmarks is None:
        return frame
    mp_draw.draw_landmarks(
        frame,
        hand_landmarks,
        mp_hands.HAND_CONNECTIONS,
        mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
        mp_draw.DrawingSpec(color=(0, 200, 255), thickness=2),
    )
    return frame

def _normalize_single_hand(points):
    arr = np.asarray(points, dtype=np.float32)
    if arr.size == 0:
        return [0.0] * HALF_FEATURES

    arr = arr.reshape(-1, 2)
    x = arr[:, 0]
    y = arr[:, 1]

    x_min, x_max = float(np.min(x)), float(np.max(x))
    y_min, y_max = float(np.min(y)), float(np.max(y))

    if abs(x_max - x_min) < 1e-8:
        x_max = x_min + 1.0
    if abs(y_max - y_min) < 1e-8:
        y_max = y_min + 1.0

    x_norm = np.clip((x - x_min) / (x_max - x_min), 0.0, 1.0)
    y_norm = np.clip((y - y_min) / (y_max - y_min), 0.0, 1.0)

    feat = []
    for xi, yi in zip(x_norm[:21], y_norm[:21]):
        feat.extend([float(xi), float(yi)])

    if len(feat) < HALF_FEATURES:
        feat.extend([0.0] * (HALF_FEATURES - len(feat)))

    return feat[:HALF_FEATURES]

def normalize_landmarks_improved(hands_landmarks, frame_shape=None):
    if not hands_landmarks:
        return [0.0] * FEATURES

    features = []
    for hand in hands_landmarks[:2]:
        if hasattr(hand, "landmark"):
            points = [(lm.x, lm.y) for lm in hand.landmark]
        else:
            points = hand
        features.extend(_normalize_single_hand(points))

    if len(features) < FEATURES:
        features.extend([0.0] * (FEATURES - len(features)))

    return features[:FEATURES]

def extract_hand_landmarks(results):
    if results is None or not getattr(results, "multi_hand_landmarks", None):
        return []
    return results.multi_hand_landmarks[:2]

def hands_detected(results) -> bool:
    return bool(getattr(results, "multi_hand_landmarks", None))