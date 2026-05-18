import customtkinter as ctk
from voxsign.ai.translator import smart_translate
from voxsign.ai.speaker import Speaker

class TextMode(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)

        self.entry = ctk.CTkEntry(self, width=400)
        self.entry.pack(pady=20)

        self.output = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=20))
        self.output.pack(pady=20)

        ctk.CTkButton(
            self,
            text="Translate",
            command=self.translate
        ).pack(pady=10)

    def translate(self):
        text = self.entry.get()

        translated = smart_translate(text, "fr")
        self.output.configure(text=translated)

        Speaker.speak(translated, "fr")