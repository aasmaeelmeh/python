import customtkinter as ctk

class SettingsPanel(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs):  
        super().__init__(parent, **kwargs)
        self.app = app
        self.title_label = ctk.CTkLabel(self, text="⚙️ Settings", 
                                      font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.pack(pady=20)
        lang_frame = ctk.CTkFrame(self)
        lang_frame.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(lang_frame, text="Language:").pack(anchor="w")
        self.lang_var = ctk.StringVar(value="ar")
        langs = [("العربية", "ar"), ("Français", "fr"), ("English", "en")]
        for text, code in langs:
            ctk.CTkRadioButton(lang_frame, text=text, variable=self.lang_var, 
                             value=code).pack(anchor="w", pady=2)
        
        model_frame = ctk.CTkFrame(self)
        model_frame.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(model_frame, text="Model:").pack(anchor="w")
        self.model_var = ctk.StringVar(value="onnx")
        ctk.CTkRadioButton(model_frame, text="ONNX (Fast)", variable=self.model_var, 
                         value="onnx").pack(anchor="w")
        ctk.CTkRadioButton(model_frame, text="TensorFlow", variable=self.model_var, 
                         value="tf").pack(anchor="w")
        ctk.CTkButton(self, text="Apply Settings", 
                     command=self.apply_settings).pack(pady=30)

    def apply_settings(self):
        if self.app:
            self.app.current_lang = self.lang_var.get()
            print(f" Settings applied: Lang={self.lang_var.get()}, Model={self.model_var.get()}")