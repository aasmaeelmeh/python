import customtkinter as ctk
from collections import deque

class HistoryPanel(ctk.CTkFrame):
    def __init__(self, parent, app=None, **kwargs): 
        super().__init__(parent, **kwargs)
        self.app = app
        self.history = deque(maxlen=20)  # آخر 20 prediction
        self.title_label = ctk.CTkLabel(self, text="📜 Recent Gestures", 
                                      font=ctk.CTkFont(size=16, weight="bold"))
        self.title_label.pack(pady=10)
        self.history_listbox = ctk.CTkTextbox(self, height=400, state="disabled")
        self.history_listbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.clear_btn = ctk.CTkButton(self, text="Clear History", 
                                     command=self.clear_history)
        self.clear_btn.pack(pady=5)

    def add(self, gesture):
        if gesture:
            self.history.append(gesture)
            self.update_display()

    def update_display(self):
        self.history_listbox.configure(state="normal")
        self.history_listbox.delete("1.0", "end")
        for item in reversed(list(self.history)):
            self.history_listbox.insert("end", f"• {item}\n")
        self.history_listbox.configure(state="disabled")
        self.history_listbox.see("end")

    def clear_history(self):
        self.history.clear()
        self.update_display()