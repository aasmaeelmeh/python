from __future__ import annotations
import os
import socket
from typing import Dict
import requests
from deep_translator import GoogleTranslator
from voxsign.config import Config

LOCAL_DICT: Dict[str, str] = {
    "hello": "سلام",
    "thanks": "شكرا",
    "help": "عاونني",
    "danger": "خطر",
    "yes": "نعم",
    "no": "لا",
    "good morning": "صباح الخير",
    "good night": "تصبح على خير",
}

class SmartTranslator:
    def __init__(self):
        self.cache: dict[str, str] = {}
        try:
            self.translator = GoogleTranslator(source="auto")
        except Exception:
            self.translator = None

    def is_online(self) -> bool:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=1.5)
            return True
        except Exception:
            return False

    def translate(self, text: str, target: str = "ar") -> str:
        if not text or not text.strip():
            return ""

        key = f"{text.lower().strip()}::{target}"
        if key in self.cache:
            return self.cache[key]

        low = text.lower().strip()
        if low in LOCAL_DICT and target in {"ar", "darija"}:
            self.cache[key] = LOCAL_DICT[low]
            return self.cache[key]

        if self.is_online() and self.translator is not None:
            try:
                result = self.translator.translate(text, target)
                if hasattr(result, "text"):
                    result = result.text
                result = str(result).strip()
                if result:
                    self.cache[key] = result
                    return result
            except Exception:
                pass

        self.cache[key] = text
        return text

translator = SmartTranslator()

def smart_translate(text: str, target: str = "ar") -> str:
    return translator.translate(text, target)

def save_online(text: str, translated: str, source: str = "sign", target: str = "ar", confidence: float = 0.0, mode: str = "WORD"):
    api_url = os.getenv("TRANSLATION_API_URL", str(Config.TRANSLATION_API_URL))
    secret = os.getenv("INTERNAL_API_SECRET", str(Config.INTERNAL_API_SECRET))
    payload = {
        "text": text,
        "translated_text": translated,
        "source_lang": source,
        "target_lang": target,
        "confidence": confidence,
        "mode": mode,
    }
    try:
        requests.post(
            api_url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "X-Internal-Secret": secret,
            },
            timeout=3,
        )
    except Exception:
        pass