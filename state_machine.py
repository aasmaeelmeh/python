from __future__ import annotations
from collections import deque
from statistics import mode, StatisticsError

class GestureStateMachine:
    def __init__(self, mode_name: str = "WORD"):
        self.mode_name = mode_name
        self.window = deque(maxlen=5)
        self.words = []
        self.last_output = ""
        self.last_confidence = 0.0

    def add_gesture(self, gesture: str, confidence: float = 0.0):
        if not gesture or confidence < 0.75:
            return None

        self.window.append(gesture)
        if len(self.window) < self.window.maxlen:
            return None

        try:
            stable = mode(self.window)
        except StatisticsError:
            stable = self.window[-1]

        if stable == self.last_output:
            return None

        self.last_output = stable
        self.last_confidence = float(confidence)

        if self.mode_name == "WORD":
            self.words = [stable]
            return stable

        self.words.append(stable)
        return " ".join(self.words).strip()

    def switch_mode(self, mode_name: str):
        self.mode_name = mode_name
        self.reset()

    def reset(self):
        self.window.clear()
        self.words = []
        self.last_output = ""
        self.last_confidence = 0.0

    def get_current_output(self):
        return " ".join(self.words).strip() if self.words else ""

    def __repr__(self):
        return f"GestureStateMachine(mode_name={self.mode_name!r}, last_output={self.last_output!r})"