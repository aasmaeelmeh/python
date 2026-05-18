import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import time
from voxsign.ai.camera_worker import CameraWorker

class SignMode(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.build_ui()

        if not hasattr(self.app, 'camera') or not self.app.camera.is_alive():
            self.app.camera = CameraWorker(self.app)
            self.app.camera.start()

        self.update_display()
        self.current_lang = "ar"

    def build_ui(self):
        top_frame = ctk.CTkFrame(self)
        top_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(top_frame, text="← Back", 
                     command=self.app.show_home).pack(side="left")
        mode_frame = ctk.CTkFrame(top_frame)
        mode_frame.pack(side="right")
        
        self.mode_word_btn = ctk.CTkButton(mode_frame, text="Word Mode 💬", 
                                         command=lambda: self.switch_mode("WORD"),
                                         width=120)
        self.mode_word_btn.pack(side="left", padx=5)
        
        self.mode_spell_btn = ctk.CTkButton(mode_frame, text="Spelling Mode ✍️", 
                                          command=lambda: self.switch_mode("SPELLING"),
                                          width=120)
        self.mode_spell_btn.pack(side="left", padx=5)
        self.video_label = ctk.CTkLabel(self, text="📹 Camera Loading...", 
                                      width=900, height=550)
        self.video_label.pack(pady=20)
        pred_frame = ctk.CTkFrame(self)
        pred_frame.pack(fill="x", padx=20, pady=10)
        
        self.pred_label = ctk.CTkLabel(pred_frame, text="Waiting for gesture...", 
                                     font=ctk.CTkFont(size=28, weight="bold"))
        self.pred_label.pack(pady=10)
        
        self.conf_label = ctk.CTkLabel(pred_frame, text="Confidence: 0%", 
                                     font=ctk.CTkFont(size=20))
        self.conf_label.pack()
        self.gemini_frame = ctk.CTkFrame(self)
        self.gemini_frame.pack(fill="x", padx=20, pady=10)
        
        self.gemini_label = ctk.CTkLabel(self.gemini_frame, 
                                       text="🤖 Gemini AI:Pret à repondre",
                                       font=ctk.CTkFont(size=18))
        self.gemini_label.pack(pady=10)

        lang_frame = ctk.CTkFrame(self)
        lang_frame.pack(fill="x", padx=20, pady=5)
        
        self.lang_var = ctk.StringVar(value="ar")
        langs = [("عربية", "ar"), ("فرنسية", "fr"), ("English", "en")]
        for text, value in langs:
            ctk.CTkRadioButton(lang_frame, text=text, variable=self.lang_var,
                             value=value, command=self.on_lang_change).pack(side="left", padx=10)

        ctk.CTkButton(self, text="⏹️ Stop Camera", 
                     command=self.stop_camera).pack(pady=10)

    def switch_mode(self, mode):
        if hasattr(self.app, 'state_machine'):
            result = self.app.state_machine.switch_mode(mode)
            self.pred_label.configure(text=result)
            self.mode_word_btn.configure(fg_color="blue" if mode == "WORD" else "gray50")
            self.mode_spell_btn.configure(fg_color="blue" if mode == "SPELLING" else "gray50")
        
        print(f"🔄 Mode switched to: {mode}")

    def on_lang_change(self):
        self.current_lang = self.lang_var.get()
        print(f"🌐 Language: {self.current_lang}")

    def update_display(self):
        with self.app.frame_lock:
            frame = self.app.shared_frame
            pred = self.app.shared_pred
            conf = self.app.shared_conf

        if frame is not None:
            frame_display = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            frame_resized = cv2.resize(frame_display, (900, 550))
            if pred and conf > 0.4:
                cv2.putText(frame_resized, pred, (20, 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            
            img = Image.fromarray(frame_resized)
            photo = ImageTk.PhotoImage(img)
            self.video_label.configure(image=photo, text="")
            self.video_label.image = photo  

        if pred and conf > 0.4:
            self.pred_label.configure(text=pred)
            self.conf_label.configure(text=f"Confidence: {conf:.1%}")

            if "mot :" in pred or len(pred.split()) > 1:
                self.gemini_label.configure(text=f"🤖 Gemini: {pred}")
        elif conf < 0.4:
            self.pred_label.configure(text=" Gesture not clear ")
            self.conf_label.configure(text="Confidence too low")
        else:
            self.pred_label.configure(text=" Waiting for gesture...")
        
        self.after(30, self.update_display)  

    def stop_camera(self):
        if hasattr(self.app, 'camera') and self.app.camera.is_alive():
            self.app.camera.stop()
            self.app.camera.join(timeout=2)
            self.video_label.configure(image="", text=" Camera Stopped")
            print(" Camera stopped")
