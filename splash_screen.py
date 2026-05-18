import customtkinter as ctk
from PIL import Image

class SplashScreen(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        logo = Image.open("assets/logo.png")
        self.label = ctk.CTkLabel(
            self,
            text="",
            image=ctk.CTkImage(logo, size=(200,200))
        )
        self.label.pack(expand=True)
        self.text = ctk.CTkLabel(
            self,
            text=" Sign Translator",
            font=ctk.CTkFont(size=30, weight="bold")
        )
        self.text.pack(pady=20)
        self.after(3000, self.next)

    def next(self):
        self.app.show_home() 