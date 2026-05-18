import customtkinter as ctk

class HomeScreen(ctk.CTkFrame):
    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, **kwargs)
        self.app = app
        title = ctk.CTkLabel(self, text="🇲🇦 MoroSign AI Pro", 
                           font=ctk.CTkFont(size=36, weight="bold"))
        title.pack(pady=50)
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(expand=True)
        sign_btn = ctk.CTkButton(btn_frame, text="📹 Sign Mode", 
                               font=ctk.CTkFont(size=24),
                               height=80, command=self.open_sign)  
        sign_btn.pack(pady=30, padx=100, fill="x")
        text_btn = ctk.CTkButton(btn_frame, text="💬 Text Mode", 
                               font=ctk.CTkFont(size=24),
                               height=80, command=self.open_text)  
        text_btn.pack(pady=20, padx=100, fill="x")
        stats_btn = ctk.CTkButton(btn_frame, text="📊 Stats & Settings", 
                                font=ctk.CTkFont(size=20),
                                height=60, command=self.app.show_settings)
        stats_btn.pack(pady=20, padx=100, fill="x")

    def open_sign(self):
        self.app.show_sign_mode()

    def open_text(self):
        self.app.show_text_mode()