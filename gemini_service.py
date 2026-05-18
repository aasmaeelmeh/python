from __future__ import annotations
import os
from datetime import datetime
from typing import Optional
import google.generativeai as genai

_singleton = None

class GeminiDarijaService:
    def __init__(self):
        self.chat_history = []
        self.system_prompt = "Assistant de VoxSign , je parle en dialecte marocain"
        api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = None
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")

    def chat(self, sign_text: str) -> str:
        if self.model is None:
            return "Gemini est indisponible"

        try:
            ts = datetime.now().strftime("%H:%M")
            self.chat_history.append(f"[{ts}] Sign: {sign_text}")
            context = "\n".join(self.chat_history[-6:])
            prompt = f"{self.system_prompt}\n\n{context}\n\nTa réponse en dialecte marocain :"
            response = self.model.generate_content(prompt)
            reply = getattr(response, "text", "").strip() or "Je t'ai compris, continue!"
            self.chat_history.append(f"[{ts}] AI: {reply}")
            return reply
        except Exception:
            return "Je t'ai compris, continue!"

def get_gemini() -> Optional[GeminiDarijaService]:
    global _singleton
    if _singleton is None:
        _singleton = GeminiDarijaService()
    return _singleton