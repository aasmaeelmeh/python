from __future__ import annotations
import queue
import threading
from typing import Optional
import pyttsx3

class Speaker:
    def __init__(self):
        self._queue = queue.Queue()
        self._lock = threading.Lock()
        self._running = True
        self._engine = pyttsx3.init()
        self._voices = self._engine.getProperty("voices")
        self._engine.setProperty("rate", 175)
        self._engine.setProperty("volume", 1.0)
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def _pick_voice(self, lang: str) -> Optional[str]:
        lang = (lang or "").lower()
        tokens = {
            "ar": ["ar", "arab", "arabic"],
            "fr": ["fr", "french"],
            "en": ["en", "english"],
            "es": ["es", "spanish"],
        }.get(lang, [lang])

        for voice in self._voices:
            voice_id = getattr(voice, "id", "").lower()
            voice_name = getattr(voice, "name", "").lower()
            if any(tok in voice_id or tok in voice_name for tok in tokens):
                return voice.id
        return None

    def set_lang(self, lang: str):
        voice_id = self._pick_voice(lang)
        if voice_id:
            self._engine.setProperty("voice", voice_id)

    def speak(self, text: str, lang: str = "en"):
        if text and text.strip():
            self._queue.put((text.strip(), lang))

    def stop(self):
        self._running = False
        try:
            self._engine.stop()
        except Exception:
            pass

    def _run(self):
        while self._running:
            try:
                text, lang = self._queue.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                with self._lock:
                    self.set_lang(lang)
                    self._engine.stop()
                    self._engine.say(text)
                    self._engine.runAndWait()
            except Exception:
                pass
            finally:
                self._queue.task_done()

speaker = Speaker()