import matplotlib.pyplot as plt
from collections import deque

class ConfidenceGraph:
    def _init_(self, size=60):
        self.values = deque(maxlen=size)

    def add(self, v):
        self.values.append(v)

    def show(self):
        if len(self.values) < 2:
            return
        plt.figure(figsize=(10,4))
        plt.title("AI Confidence")
        plt.plot(self.values)
        plt.ylim(0,1)
        plt.xlabel("Frame")
        plt.ylabel("Confidence")
        plt.grid(True)
        plt.show()    