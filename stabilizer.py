from collections import deque
from statistics import mode


class Stabilizer:
    def __init__(self, window_size=5):
        self.window = deque(maxlen=window_size)

    def add(self, prediction):
        if prediction is None:
            return None

        self.window.append(prediction)

        if len(self.window) == self.window.maxlen:
            try:
                return mode(self.window)
            except:
                return self.window[-1]

        return None

    def reset(self):
        self.window.clear()