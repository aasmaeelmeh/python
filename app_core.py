from __future__ import annotations
import threading
from dataclasses import dataclass
from typing import Optional
import numpy as np
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot
from voxsign.ai.camera_worker import CameraWorker
from voxsign.ai.gemini_service import get_gemini
from voxsign.ai.speaker import speaker
from voxsign.ai.state_machine import GestureStateMachine
from voxsign.ai.translator import save_online, smart_translate
from voxsign.config import Config

@dataclass
class RuntimeState:
    frame: Optional[np.ndarray] = None
    prediction: str = ""
    confidence: float = 0.0

class VoxSignCore(QObject):
    frame_ready = pyqtSignal(np.ndarray)
    prediction_ready = pyqtSignal(str, float)
    sentence_ready = pyqtSignal(str)
    status_update = pyqtSignal(str)
    confidence_update = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.config = Config
        self._lock = threading.Lock()
        self._running = False
        self._state = RuntimeState()
        self.state_machine = GestureStateMachine()
        self.camera_worker: Optional[CameraWorker] = None

    @pyqtSlot()
    def start(self):
        if self._running:
            return
        errors = self.config.validate()
        if errors:
            self.status_update.emit(" | ".join(errors))
            return
        self.camera_worker = CameraWorker(self)
        self.camera_worker.status_ready.connect(self.status_update.emit)
        self.camera_worker.start()
        self._running = True
        self.status_update.emit(" Camera started")

    @pyqtSlot()
    def stop(self):
        if self.camera_worker and self.camera_worker.is_alive():
            self.camera_worker.stop()
            self.camera_worker.join(timeout=3.0)
        self.camera_worker = None
        self._running = False
        self.status_update.emit("Stopped")

    def update_frame(self, frame: np.ndarray, pred: str, conf: float):
        with self._lock:
            self._state = RuntimeState(frame=frame.copy(), prediction=pred, confidence=conf)

        self.frame_ready.emit(frame)
        self.prediction_ready.emit(pred, conf)
        self.confidence_update.emit(conf)

        if pred and conf >= self.config.MIN_CONFIDENCE:
            result = self.state_machine.add_gesture(pred, conf)
            if result:
                self.sentence_ready.emit(result)
                self.trigger_ai(result, conf)

    def trigger_ai(self, text: str, confidence: float = 0.0):
        try:
            gemini_client = get_gemini()
            if gemini_client:
                reply = gemini_client.chat(text)
                self.sentence_ready.emit(reply)
                speaker.speak(reply, "ar")

            translated = smart_translate(text, "ar")
            save_online(
                text=text,
                translated=translated,
                source="sign",
                target="ar",
                confidence=confidence,
                mode=self.state_machine.mode_name,
            )
        except Exception as e:
            self.status_update.emit(f"AI error: {e}")

    @pyqtSlot(str)
    def switch_mode(self, mode: str):
        self.state_machine.switch_mode(mode)
        self.status_update.emit(f"Mode: {mode}")

    @property
    def is_running(self) -> bool:
        return self._running